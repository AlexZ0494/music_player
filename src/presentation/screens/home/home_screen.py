from kivy.clock import Clock
from kivy.factory import Factory
from kivy.properties import ObjectProperty
from kivymd.uix.boxlayout import MDBoxLayout

# legacy — переедет на следующих шагах
# from View.list_cards import ListCard
# from View.online_page import online_page
# from Modules.db_commnads import get_favorites_genres

from src.core.audio.models import Track
from src.core.audio.player import AudioPlayer
from src.core.audio.compat import SoundCompat
from src.presentation.adaptive.profile import DeviceProfile


class HomeScreen(MDBoxLayout):
    profile = ObjectProperty(None)
    _layout = None

    def __init__(
        self,
        player: AudioPlayer,
        sound_compat: SoundCompat,
        profile: DeviceProfile,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.player = player
        self.sound_compat = sound_compat
        self.profile = profile

        # Подписываемся на события плеера (UI обновляется через callbacks)
        self.player.set_callbacks(
            on_track_changed=self._on_track_changed,
            on_state_changed=self._on_state_changed,
        )

        self.profile.bind(profile=self._rebuild)
        self._rebuild()

    # ---------- layout ----------
    def _rebuild(self, *_):
        if self._layout is not None:
            self.remove_widget(self._layout)
        self._layout = self._create_layout()
        self.add_widget(self._layout)
        Clock.schedule_once(self._wire, 0)

    def _create_layout(self):
        cls_name = {
            "phone": "HomeMobileLayout",
            "tablet": "HomeTabletLayout",
            "desktop": "HomeTabletLayout",
        }.get(self.profile.profile, "HomeTabletLayout")
        return Factory.get(cls_name)()

    def _wire(self, *_):
        nav = self._layout.ids.nav_bar
        nav.on_navigate = self._on_navigate

        # Запуск фоновых сфер
        for key in ("sphere", "sphere1", "sphere2"):
            if key in self._layout.ids:
                self._layout.ids[key].start()
            print("spheres:", [k for k in self._layout.ids if k.startswith("sphere")])
            print("sizes:",
                  [(self._layout.ids[k].pos, self._layout.ids[k].size) for k in ("sphere", "sphere1", "sphere2") if
                   k in self._layout.ids])
        # Применяем текущее состояние плеера, если что-то уже играет
        if self.player._current is not None:
            self._on_track_changed(self.player._current)
            self._on_state_changed(self.player._is_playing and not self.player._is_paused)

        self._on_navigate(nav.current)

    # ---------- reactions ----------
    def _on_navigate(self, target: str):
        content = self._layout.ids.content
        content.clear_widgets()

        # if target == "web":
        #     online_page(self._layout, self.sound_compat)
        # elif target == "home":
        #     if not get_favorites_genres():
        #         ListCard(content, "selected_genres")
        #     else:
        #         online_page(self._layout, self.sound_compat)
        # остальные вкладки — TODO

    def _on_track_changed(self, track: Track):
        if self._layout is not None and "name_track" in self._layout.ids:
            self._layout.ids.name_track.text = track.display_name

    def _on_state_changed(self, playing: bool):
        if self._layout is not None and "play_pause" in self._layout.ids:
            self._layout.ids.play_pause.icon = "pause" if playing else "play"