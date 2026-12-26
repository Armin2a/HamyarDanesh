import os
os.environ["KIVY_TEXT"] = "sdl2"

from pathlib import Path

from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.metrics import dp

# مسیر فونت
BASE_DIR = Path(__file__).resolve().parent
FONT_PATH = BASE_DIR / "assets" / "fonts" / "IRANSans.ttf"

if not FONT_PATH.exists():
    raise FileNotFoundError(
        f"Font not found: {FONT_PATH}"
    )

# ثبت فونت
LabelBase.register(
    name="PersianFont",
    fn_regular=str(FONT_PATH)
)

from kivymd.app import MDApp
from kivymd.font_definitions import theme_font_styles
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel

import arabic_reshaper
from bidi.algorithm import get_display


class TestApp(MDApp):

    def build(self):

        # ثبت استایل اختصاصی فونت در KivyMD
        if "PersianTest" not in theme_font_styles:
            theme_font_styles.append("PersianTest")

        self.theme_cls.font_styles["PersianTest"] = [
            "PersianFont",  # Font name
            20,             # Font size
            False,          # Bold
            0               # Letter spacing
        ]

        root = MDBoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(15)
        )

        sample = "سوالات طبقه بندی شده"

        # --------------------------------
        # Method 1: SDL2 RTL
        # --------------------------------

        title1 = MDLabel(
            text="Method 1: SDL2 RTL",
            halign="left",
            size_hint_y=None,
            height=dp(35)
        )

        label1 = MDLabel(
            text=sample,
            font_style="PersianTest",
            font_direction="rtl",
            font_script_name="Arab",
            halign="right",
            valign="middle",
            size_hint_y=None,
            height=dp(70),
            text_size=(Window.width - dp(30), None)
        )

        # --------------------------------
        # Method 2: Reshaper + Bidi
        # --------------------------------

        title2 = MDLabel(
            text="Method 2: Reshaper + Bidi",
            halign="left",
            size_hint_y=None,
            height=dp(35)
        )

        processed_text = get_display(
            arabic_reshaper.reshape(sample)
        )

        label2 = MDLabel(
            text=processed_text,
            font_style="PersianTest",
            halign="right",
            valign="middle",
            size_hint_y=None,
            height=dp(70),
            text_size=(Window.width - dp(30), None)
        )

        # اضافه کردن ویجت‌ها
        root.add_widget(title1)
        root.add_widget(label1)

        root.add_widget(title2)
        root.add_widget(label2)

        # بررسی فونت اعمال‌شده
        print("Provider:", label1._label.__class__.__module__)
        print("Label 1 font:", label1.font_name)
        print("Label 2 font:", label2.font_name)

        return root


TestApp().run()