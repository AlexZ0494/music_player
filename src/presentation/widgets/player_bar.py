from kivymd.uix.boxlayout import MDBoxLayout
from kivy.properties import StringProperty, BooleanProperty, ObjectProperty


class PlayerBar(MDBoxLayout):
    track_name = StringProperty("")
    is_playing = BooleanProperty(False)
    on_play_pause = ObjectProperty(None, allownone=True)
    on_next = ObjectProperty(None, allownone=True)
    on_prev = ObjectProperty(None, allownone=True)

    def toggle_play(self):
        self.is_playing = not self.is_playing
        if self.on_play_pause:
            self.on_play_pause()

    def next_track(self):
        if self.on_next:
            self.on_next()

    def prev_track(self):
        if self.on_prev:
            self.on_prev()