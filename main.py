import os

os.environ["KIVY_TEXT"] = "sdl2"
from kivy.config import Config
Config.set('graphics', 'width', '350')
Config.set('graphics', 'height', '600')

from kivy.core.text import LabelBase
LabelBase.register(name="PersianFont", fn_regular="assets/fonts/IRANSans.ttf")

from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager
from screens.home_screen import HomeScreen
from screens.quiz_screen import QuizScreen
from screens.endquiz_screen import EndQuizScreen
from screens.about_screen import AboutScreen
from screens.descriptive_questions_screen import DescriptiveQuestionsScreen
from screens.smart_quiz_screen import SmartQuizScreen
from database import DataBase
from kivy.core.text import Label as CoreLabel
print("TEXT PROVIDER:", CoreLabel.__module__)
from bidi.algorithm import get_display
import arabic_reshaper
import re
from kivy.resources import resource_find
from kivymd.uix.label import MDLabel

print("KV FILE:", resource_find("myquiz.kv"))
class MyQuiz(MDApp):

    def persian_text(self, text):
        return get_display(arabic_reshaper.reshape(text))

    def persian_multiline(self, text, max_width, font_size, font_name="PersianFont"):

        def convert(line):
            return get_display(arabic_reshaper.reshape(line))

        def measure(line):
            label = CoreLabel(
                text=convert(line),
                font_name=font_name,
                font_size=font_size
            )
            label.refresh()
            return label.texture.size[0]

        def split_long_word(word):

            parts = []
            current_part = ""

            for char in word:

                test_part = current_part + char + "-"

                if measure(test_part) <= max_width:
                    current_part += char

                else:
                    if current_part:
                        parts.append(current_part + "-")
                        current_part = char
                    else:
                        current_part += char

            if current_part:
                parts.append(current_part)

            return parts

        result = []

        for paragraph in text.split("\n"):

            tokens = re.findall(r'\s+|\S+', paragraph)

            current_line = ""
            pending_spaces = ""

            for token in tokens:

                if token.isspace():

                    if current_line:
                        pending_spaces += token
                    else:
                        current_line += token

                    continue

                words = (
                    split_long_word(token)
                    if measure(token) > max_width
                    else [token]
                )

                first_part = True

                for word in words:

                    spaces = pending_spaces if first_part else ""
                    test_line = current_line + spaces + word

                    if measure(test_line) <= max_width:
                        current_line = test_line

                    else:
                        if current_line:
                            result.append(convert(current_line))

                        current_line = word

                    first_part = False

                pending_spaces = ""

            if current_line or pending_spaces:
                result.append(convert(current_line + pending_spaces))

        return "\n".join(result)

    def build(self):

        

        print("REGISTERED STYLES:")
        print(list(self.theme_cls.font_styles.keys()))

        # تست Theme Manager
        test_label = MDLabel()

        print("\n========== THEME TEST ==========")

        print("APP THEME ID:", id(self.theme_cls))
        print("LABEL THEME ID:", id(test_label.theme_cls))

        print(
            "APP STYLES:",
            list(self.theme_cls.font_styles.keys())
        )

        print(
            "LABEL STYLES:",
            list(test_label.theme_cls.font_styles.keys())
        )

        print(
            "LABEL HAS TITLE:",
            "PersianMenuTitle" in test_label.theme_cls.font_styles
        )

        print(
            "LABEL HAS DESCRIPTION:",
            "PersianMenuDescription" in test_label.theme_cls.font_styles
        )

        print("================================\n")

        sm = ScreenManager()

        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(QuizScreen(name='quiz'))
        sm.add_widget(EndQuizScreen(name='end_quiz'))
        sm.add_widget(AboutScreen(name='about'))
        sm.add_widget(DescriptiveQuestionsScreen(name='descriptive_questions'))
        sm.add_widget(SmartQuizScreen(name='smart_quiz'))

        self.data_base = DataBase()

        sm.current = 'home'

        return sm

if __name__ == '__main__':
    MyQuiz().run()