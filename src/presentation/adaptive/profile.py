from kivy.core.window import Window
from kivy.event import EventDispatcher
from kivy.metrics import dp
from kivy.properties import StringProperty, NumericProperty
from kivy.clock import Clock


class DeviceProfile(EventDispatcher):
    """Определяет класс устройства по короткой стороне экрана в dp."""
    profile = StringProperty("phone")        # phone | tablet | desktop
    orientation = StringProperty("portrait")
    width_dp = NumericProperty(0)
    height_dp = NumericProperty(0)

    PHONE_MAX = dp(600)
    TABLET_MAX = dp(960)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._trigger = Clock.create_trigger(self._update, 0.15)
        Window.bind(size=self._on_resize)
        self._update()

    def _on_resize(self, *_):
        self._trigger()

    def _update(self, *_):
        w, h = Window.width, Window.height
        short = min(w, h)
        self.width_dp = w
        self.height_dp = h
        self.orientation = "landscape" if w > h else "portrait"
        if short < self.PHONE_MAX:
            self.profile = "phone"
        elif short < self.TABLET_MAX:
            self.profile = "tablet"
        else:
            self.profile = "desktop"