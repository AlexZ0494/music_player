import random
from kivy.uix.widget import Widget
from kivy.animation import Animation
from kivy.core.window import Window


class FloatingSphere(Widget):
    """Анимированный фоновый шар. Запускает бесконечную цепочку анимаций."""
    _ANIM_DURATION = 30
    _STARTED = False

    def start(self):
        if self._STARTED:
            return
        self._STARTED = True
        self._animate()

    def _animate(self, *_):
        w, h = Window.size
        x = random.randint(-1, max(1, w // 100)) * 100
        y = random.randint(-max(1, self.height // 100), max(1, h // 100)) * 100
        anim = Animation(x=x, y=y, duration=self._ANIM_DURATION)
        anim.bind(on_complete=self._animate)
        anim.start(self)