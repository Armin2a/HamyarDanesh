from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivy.utils import get_color_from_hex
import arabic_reshaper
from bidi.algorithm import get_display

from kivy.properties import StringProperty, NumericProperty
import kivyir

from kivymd.uix.textfield import MDTextField


class PersianMDTextField(MDTextField):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.text_language = "fa"

class SmartQuizScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = MDApp.get_running_app()

    def go_back(self):
        if self.manager:
            self.manager.current = "home"

    def limit_text(self, field):
        if len(field.text) > field.max_text_length:
            field.text = field.text[:field.max_text_length]