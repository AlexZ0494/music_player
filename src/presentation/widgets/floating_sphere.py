import random

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import NumericProperty
from kivy.uix.widget import Widget


class FloatingSphere(Widget):
    # На сколько радиусов центр может выходить за край экрана.
    # 0.1 ≈ максимум ~56% сферы за экраном (чуть больше половины).
    overhang_ratio = NumericProperty(0.1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._anim = None
        self._started = False
        self._resize_trigger = Clock.create_trigger(self._on_resize, 0.2)
        Window.bind(size=self._on_window_resize)

    def on_kv_post(self, base_widget):
        # KV уже применило size/pos
        self.start()

    def start(self):
        if self._started:
            return
        self._started = True
        x, y = self._random_pos()
        self.pos = (x, y)
        self._animate()

    # ---------- границы ----------
    def _bounds(self):
        w, h = Window.size
        r = self.width / 2.0
        margin = r * self.overhang_ratio

        # pos — это левый нижний угол. Центр = pos + r.
        # Разрешаем центру выходить за экран на margin.
        x_min = -r - margin
        x_max = w - r + margin
        y_min = -r - margin
        y_max = h - r + margin

        # Если экран меньше сферы — центрируем
        if x_max < x_min:
            x_min = x_max = (w - self.width) / 2.0
        if y_max < y_min:
            y_min = y_max = (h - self.height) / 2.0
        return x_min, x_max, y_min, y_max

    def _random_pos(self):
        x_min, x_max, y_min, y_max = self._bounds()
        return random.uniform(x_min, x_max), random.uniform(y_min, y_max)

    # ---------- анимация ----------
    def _animate(self, *_):
        if not self._started:
            return
        x_min, x_max, y_min, y_max = self._bounds()
        x = random.uniform(x_min, x_max)
        y = random.uniform(y_min, y_max)
        duration = random.uniform(20, 40)
        self._anim = Animation(x=x, y=y, duration=duration, t="in_out_sine")
        self._anim.bind(on_complete=self._animate)
        self._anim.start(self)

    # ---------- resize ----------
    def _on_window_resize(self, *_):
        self._resize_trigger()

    def _on_resize(self, *_):
        if self._anim:
            self._anim.cancel(self)
        x_min, x_max, y_min, y_max = self._bounds()
        self.x = min(max(self.x, x_min), x_max)
        self.y = min(max(self.y, y_min), y_max)
        if self._started:
            self._animate()