"""Аудиоплеер на pygame.mixer. Не знает про UI."""
import io
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Optional, Sequence

import pygame
from kivy.clock import Clock

from src.core.audio.models import Track

# один раз при импорте модуля — но внутри guards
if not pygame.mixer.get_init():
    pygame.mixer.init()


class AudioPlayer:
    """
    Плеер с фоновой загрузкой и предзагрузкой следующего трека.
    События — через callback-и (Observer), UI подписывается сам.
    """

    POLL_INTERVAL = 0.5            # как часто проверять смену трека (сек)
    HTTP_TIMEOUT = 15              # сек на запрос
    TRANSITION_POS_THRESHOLD = 500 # мс: pos < 500 после > 1000 = сменился трек

    def __init__(self, http_headers: Optional[dict] = None, max_workers: int = 3):
        self._headers = http_headers or {}
        self._executor = ThreadPoolExecutor(
            max_workers=max_workers, thread_name_prefix="audio"
        )

        self._playlist: list[Track] = []
        self._index: int = -1
        self._current: Optional[Track] = None
        self._is_playing: bool = False
        self._is_paused: bool = False
        self._last_pos: int = 0
        self._poll_event = None
        self._destroyed: bool = False

        # callbacks
        self._on_track_changed: Optional[Callable[[Track], None]] = None
        self._on_state_changed: Optional[Callable[[bool], None]] = None

    # ---------- API для UI ----------
    def set_callbacks(
        self,
        on_track_changed: Optional[Callable[[Track], None]] = None,
        on_state_changed: Optional[Callable[[bool], None]] = None,
    ) -> None:
        self._on_track_changed = on_track_changed
        self._on_state_changed = on_state_changed

    def set_playlist(self, tracks: Sequence[Track]) -> None:
        self._playlist = list(tracks)

    def play_track(self, track: Track, playlist_index: int = -1) -> None:
        """Запустить трек. `playlist_index` — позиция в текущем плейлисте (для prev/next)."""
        if (
            self._current
            and self._current.id == track.id
            and self._is_paused
        ):
            self._resume()
            return

        self._stop_polling()
        if playlist_index >= 0:
            self._index = playlist_index
        elif track in self._playlist:
            self._index = self._playlist.index(track)
        else:
            self._index = -1

        self._executor.submit(self._load_and_play, track)

    def toggle_pause(self) -> None:
        if self._current is None:
            return
        if self._is_paused:
            self._resume()
        elif self._is_playing:
            self._pause()

    def next_track(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index + 1) % len(self._playlist)
        self._executor.submit(self._load_and_play, self._playlist[self._index])

    def prev_track(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index - 1) % len(self._playlist)
        self._executor.submit(self._load_and_play, self._playlist[self._index])

    def shutdown(self) -> None:
        self._destroyed = True
        self._stop_polling()
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self._executor.shutdown(wait=False)

    # ---------- внутренности ----------
    def _fetch(self, url: str) -> io.BytesIO:
        import requests
        r = requests.get(url, headers=self._headers, timeout=self.HTTP_TIMEOUT)
        r.raise_for_status()
        return io.BytesIO(r.content)

    def _load_and_play(self, track: Track) -> None:
        """Фоновый поток: только сеть."""
        if self._destroyed:
            return
        try:
            buf = self._fetch(track.url)
        except Exception as e:
            print(f"[AudioPlayer] fetch failed: {e!r}")
            return
        # pygame.mixer.music.load()/play() — в главный поток
        Clock.schedule_once(lambda dt: self._start_playback(track, buf), 0)

    def _start_playback(self, track: Track, buf: io.BytesIO) -> None:
        """Главный поток."""
        if self._destroyed:
            return
        try:
            pygame.mixer.music.load(buf)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"[AudioPlayer] playback failed: {e!r}")
            return

        self._current = track
        self._is_playing = True
        self._is_paused = False
        self._last_pos = 0

        if self._on_track_changed:
            self._on_track_changed(track)
        self._emit_state(True)
        self._start_polling()
        self._prefetch_next()

    def _prefetch_next(self) -> None:
        if len(self._playlist) < 2:
            return
        next_idx = (self._index + 1) % len(self._playlist)
        self._executor.submit(self._fetch_for_queue, self._playlist[next_idx])

    def _fetch_for_queue(self, track: Track) -> None:
        if self._destroyed:
            return
        try:
            buf = self._fetch(track.url)
        except Exception as e:
            print(f"[AudioPlayer] queue fetch failed: {e!r}")
            return
        Clock.schedule_once(lambda dt: self._do_queue(buf), 0)

    def _do_queue(self, buf: io.BytesIO) -> None:
        if self._destroyed:
            return
        try:
            pygame.mixer.music.queue(buf)
        except Exception:
            pass

    def _pause(self) -> None:
        try:
            pygame.mixer.music.pause()
        except Exception:
            return
        self._is_paused = True
        self._emit_state(False)

    def _resume(self) -> None:
        try:
            pygame.mixer.music.unpause()
        except Exception:
            return
        self._is_paused = False
        self._emit_state(True)

    def _emit_state(self, playing: bool) -> None:
        if self._on_state_changed:
            self._on_state_changed(playing)

    def _start_polling(self) -> None:
        self._stop_polling()
        self._poll_event = Clock.schedule_interval(self._poll, self.POLL_INTERVAL)

    def _stop_polling(self) -> None:
        if self._poll_event:
            self._poll_event.cancel()
            self._poll_event = None

    def _poll(self, dt) -> bool:
        if self._destroyed or not self._is_playing or self._is_paused:
            return True
        try:
            pos = pygame.mixer.music.get_pos()
            busy = pygame.mixer.music.get_busy()
        except Exception:
            return True

        # Смена трека: (1) queue сработал и pos сбросился; (2) трек кончился и queue пуст
        reset_happened = self._last_pos > 1000 and 0 <= pos < self.TRANSITION_POS_THRESHOLD
        ended = self._last_pos > 500 and not busy

        if reset_happened or ended:
            self._handle_transition()

        self._last_pos = pos
        return True

    def _handle_transition(self) -> None:
        if not self._playlist:
            self._is_playing = False
            self._emit_state(False)
            return
        self._index = (self._index + 1) % len(self._playlist)
        track = self._playlist[self._index]
        self._current = track
        self._last_pos = 0
        if self._on_track_changed:
            self._on_track_changed(track)
        try:
            busy = pygame.mixer.music.get_busy()
        except Exception:
            busy = False
        if not busy:
            # не был заqueued — грузим вручную
            self._executor.submit(self._load_and_play, track)
        else:
            # уже играет из queue → подгрузим следующий
            self._prefetch_next()