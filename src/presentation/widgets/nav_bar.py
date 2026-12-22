from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDIconButton
from kivy.properties import StringProperty, BooleanProperty, ObjectProperty

NAV_ITEMS = [
    ("web",       "web"),
    ("home",      "home-outline"),
    ("radio",     "radio-tower"),
    ("playlist",  "playlist-music"),
    ("favorites", "heart-outline"),
    ("settings",  "cog-outline"),
]


class NavigationBar(MDBoxLayout):
    """Панель навигации. compact=True → горизонтальный снизу (mobile)."""
    current = StringProperty("web")
    compact = BooleanProperty(False)
    on_navigate = ObjectProperty(None, allownone=True)

    def on_kv_post(self, base_widget):
        self._build_items()

    def _build_items(self):
        container = self.ids.nav_container
        container.clear_widgets()
        for target, icon in NAV_ITEMS:
            btn = MDIconButton(
                icon=icon,
                icon_size="36sp" if self.compact else "40sp",
                theme_text_color="Custom",
                text_color=self._color_for(target),
            )
            btn._target = target
            btn.bind(on_press=lambda _w, t=target: self.navigate(t))
            container.add_widget(btn)

    def _color_for(self, target: str):
        if target == self.current:
            return self.theme_cls.primaryColor
        return (1, 1, 1, 0.7)

    def navigate(self, target: str):
        if target == self.current:
            return
        self.current = target
        for child in self.ids.nav_container.children:
            child.text_color = self._color_for(child._target)
        if self.on_navigate:
            self.on_navigate(target)