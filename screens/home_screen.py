from kivymd.uix.screen import MDScreen
from kivymd.toast import toast
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty
from kivymd.app import MDApp
from bidi.algorithm import get_display
import arabic_reshaper

def persian_text(text):
    return get_display(arabic_reshaper.reshape(text))

class AdvancedMenuItem(BoxLayout):
    icon = StringProperty("")
    title = StringProperty("")
    description = StringProperty("")
    badge_count = NumericProperty(0)
    index = NumericProperty(0)
    right_icon = BooleanProperty(False)
    has_description = BooleanProperty(True)
    command = ListProperty([])

    def persian_text(self, text):
        return persian_text(text)
    
    def on_touch_up(self, touch):
        if self.collide_point(*touch.pos):
            if not touch.grab_current == self:
                touch.grab(self)
                parent = self.parent
                while parent and not isinstance(parent, HomeScreen):
                    parent = parent.parent
                if parent:
                    parent.on_menu_item_click(self.index, self.title, self.command)
                return True
        return super().on_touch_up(touch)

class HomeScreen(MDScreen):
    def __init__(self, **kwargs):
        self.main_menu = [
            {'icon': 'book', 'title': 'سوالات طبقه بندی شده', 'description': 'سوالات طبقه بندی شده', 'right_icon': 'False', 'has_description': 'True', 'command':[]},
            {'icon': 'cog', 'title': 'آزمون های نمونه دولتی و تیزهوشان', 'description': 'آزمون های نمونه دولتی و تیزهوشان', 'right_icon': 'False', 'has_description': 'True', 'command':[]},
            {'icon': 'help', 'title': 'سوالات تشریحی', 'description': 'سوالات تشریحی', 'right_icon': 'False', 'has_description': 'True', 'command':[]},
            {'icon': 'clipboard-text-outline', 'title': 'آزمون هوشمند', 'description': 'آزمون تشریحی با هوش مصنوعی آفلاین', 'right_icon': 'False', 'has_description': 'True', 'command':[{"set_screen":"smart_quiz"}]},
            {'icon': 'information', 'title': 'درباره ما', 'description': 'درباره ما', 'right_icon': 'False', 'has_description': 'True', 'command':[]}
        ]
        
        self._loaded = False  # پرچم برای اطمینان از یک بار اضافه شدن
        super().__init__(**kwargs)
        self.app = MDApp.get_running_app()

    def on_kv_post(self, base_widget):
        if not self._loaded:
            self.load_menu(self.main_menu)
            self._loaded = True

    def load_menu(self, menu_data):
        self.ids.menu_list.clear_widgets()
        for i, item in enumerate(menu_data):
            menu_item = AdvancedMenuItem()
            menu_item.icon = item['icon']
            menu_item.title = item['title']
            menu_item.description = item['description']
            menu_item.right_icon = True if item['right_icon'] == 'True' else False
            menu_item.has_description = True if item['has_description'] == 'True' else False
            menu_item.command = item['command']
            menu_item.index = i   # استفاده از شمارنده حلقه به جای len()
            self.ids.menu_list.add_widget(menu_item)

    def on_menu_item_click(self, index, title, commands):
        toast(persian_text(f"{title} کلیک شد!"))
        if title == 'سوالات طبقه بندی شده':
            caqu = None
            for i in self.app.data_base.files[0]["value"]:
                if i["code"] == "caqu":
                    caqu = i["value"]

            self.load_menu(caqu)
        elif title == 'آزمون های نمونه دولتی و تیزهوشان':
            tests = None
            for i in self.app.data_base.files[0]["value"]:
                if i["code"] == "tests":
                    tests = i["value"]
            self.load_menu(tests)
        elif title == 'درباره ما':
            print(self.app.persian_text("درباره ما"))
            if self.manager:
                self.manager.current = "about"
        elif title == 'سوالات تشریحی':
            if self.manager:
                self.manager.get_screen("descriptive_questions").set_questions("tashrihi_oloom")
                self.manager.current = "descriptive_questions"
        else:
            for command in commands:
                # exec(command, {'self': self, 'manager': self.manager, 'app': self.app})
                i = command
                k = tuple(i.keys())
                k = k[0]
                print(k)
                if k == "quiz.set_question":
                    print(f"Set quiz screen questions to {i.get(k)}")
                    self.manager.get_screen("quiz").set_questions(i.get(k))
                if k == "set_screen":
                    print(f"Go to screen {i.get(k)}")
                    self.manager.current = i.get(k)
                if k == "load_menu":
                    menu_name = i.get(k)
                    menu_data = getattr(self, menu_name, None)

                    if menu_data is not None:
                        self.load_menu(menu_data)

    def show_dialog(self):
        self.dialog = MDDialog(
            title=persian_text("همیار دانش"),
            text=persian_text("برنامه نویس: آرمین علی‌آبادی"),
            buttons=[MDFlatButton(text=persian_text("بستن"), on_release=self.close_dialog)]
        )
        self.dialog.open()

    def close_dialog(self, obj):
        self.dialog.dismiss()