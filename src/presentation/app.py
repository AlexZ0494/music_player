from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.resources import resource_add_path
from kivymd.app import MDApp

from src.config.paths import ASSETS_DIR, FONTS_DIR, TEMPLATES_DIR
from src.config.settings import get_settings

from src.core.audio.player import AudioPlayer
from src.core.audio.compat import SoundCompat

from src.presentation.adaptive.profile import DeviceProfile
from src.presentation.widgets.floating_sphere import FloatingSphere  # noqa: F401
from src.presentation.widgets.nav_bar import NavigationBar         # noqa: F401
from src.presentation.screens.home.home_screen import HomeScreen


class MarsbeatApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        resource_add_path(str(ASSETS_DIR))
        LabelBase.register(
            name="Nunito-Regular",
            fn_regular=str(FONTS_DIR / "Nunito/static/Nunito-Regular.ttf"),
        )
        self.settings = get_settings()
        self.theme_cls.theme_style = self.settings.current.theme
        self.font_regular = "Nunito-Regular"

        self.profile = DeviceProfile()

        # ядро
        self.player = AudioPlayer()
        self.sound = SoundCompat(self.player)  # для legacy-кода

        self._load_kv()

    def _load_kv(self):
        for folder in ("common", "widgets", "mobile", "tablet"):
            path = TEMPLATES_DIR / folder
            if not path.exists():
                continue
            for kv in path.glob("*.kv"):
                Builder.load_file(str(kv))

    def build(self):
        Window.minimum_width = 320
        Window.minimum_height = 400
        return HomeScreen(
            player=self.player,
            sound_compat=self.sound,
            profile=self.profile,
        )

    def on_stop(self):
        self.player.shutdown()