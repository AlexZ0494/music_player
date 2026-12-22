"""Совместимый фасад над AudioPlayer для legacy-кода (online_page, ListCard)."""
from typing import Optional

from src.core.audio.models import Track
from src.core.audio.player import AudioPlayer


class SoundCompat:
    """
    Дублирует публичный API старого `Sound`:
      - playing(btn=None)   — play/pause или воспроизвести кнопку-трек
      - set_list_music(list) — задать текущий плейлист (словари file/name/autor)
      - load(url, name)     — preload без play (сохранено для совместимости)
    """

    def __init__(self, player: AudioPlayer):
        self._player = player
        self._pending: Optional[Track] = None

    def playing(self, btn=None) -> None:
        if btn is None:
            self._player.toggle_pause()
            return

        track = Track(
            id=str(getattr(btn, "id", "")),
            name=getattr(btn, "name_track", "") or "",
            artist=getattr(btn, "autor_name", "") or "",
            url=getattr(btn, "url", "") or "",
        )
        # старое соглашение: btn.id — это индекс в текущем плейлисте
        idx = -1
        try:
            idx = int(track.id)
        except (ValueError, TypeError):
            pass
        self._player.play_track(track, playlist_index=idx)

    def set_list_music(self, list_music: list) -> None:
        tracks = [
            Track(
                id=str(item.get("id", i)),
                name=item.get("name", ""),
                artist=item.get("autor", ""),
                url=item.get("file", ""),
            )
            for i, item in enumerate(list_music)
        ]
        self._player.set_playlist(tracks)

    def load(self, url: str, name_track: str) -> None:
        self._pending = Track(id=url, name=name_track, artist="", url=url)