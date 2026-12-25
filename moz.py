
# import os
# os.environ["KIVY_TEXT"] = "sdl3"

# import unicodedata
# from pathlib import Path

# from kivy.app import App
# from kivy.core.text import LabelBase
# from kivy.metrics import dp, sp
# from kivy.uix.boxlayout import BoxLayout
# from kivy.uix.label import Label
# from kivy.uix.anchorlayout import AnchorLayout
# from kivy.uix.scrollview import ScrollView

# from bidi_layout import analyze_bidi


# BASE_DIR = Path(__file__).resolve().parent
# FONT_PATH = BASE_DIR / "assets" / "fonts" / "Vazir.ttf"

# LabelBase.register(
#     name="PersianFont",
#     fn_regular=str(FONT_PATH)
# )


# def get_script(text, direction):

#     for char in text:
#         name = unicodedata.name(char, "")

#         if "ARABIC" in name:
#             return "Arab"

#         if "LATIN" in name:
#             return "Latn"

#     return "Arab" if direction == "rtl" else "Latn"


# class BidiPreview(BoxLayout):

#     def __init__(self, text, **kwargs):

#         super().__init__(
#             orientation="vertical",
#             size_hint_y=None,
#             spacing=dp(5),
#             **kwargs
#         )

#         self.text = text

#         base_direction, visual_text, runs = analyze_bidi(text)

#         # ساخت ردیف افقی برای بخش‌های متن
#         row = BoxLayout(
#             orientation="horizontal",
#             size_hint=(None, None),
#             spacing=0
#         )

#         max_height = dp(48)

#         for run in runs:

#             segment_text = run["render_text"]

#             script = get_script(
#                 run["logical_text"],
#                 run["direction"]
#             )

#             segment = Label(
#                 text=segment_text,

#                 font_name="PersianFont",
#                 font_size=sp(25),

#                 font_direction=run["direction"],
#                 font_script_name=script,
#                 text_provider="sdl3",

#                 halign="left",
#                 valign="middle",

#                 size_hint=(None, None),
#                 height=max_height
#             )

#             # محاسبه اندازه واقعی بخش
#             segment.texture_update()

#             segment.width = segment.texture_size[0]

#             row.add_widget(segment)

#         row.width = sum(
#             child.width for child in row.children
#         )

#         row.height = max_height

#         # جهت پایه مشخص می‌کند ردیف کجا قرار بگیرد.
#         alignment = AnchorLayout(
#             anchor_x=(
#                 "right" if base_direction == "rtl"
#                 else "left"
#             ),
#             anchor_y="center",
#             size_hint_y=None,
#             height=max_height
#         )

#         alignment.add_widget(row)

#         self.add_widget(alignment)

#         self.height = dp(48)


# class BidiTestApp(App):

#     def build(self):

#         root = BoxLayout(
#             orientation="vertical",
#             padding=dp(15),
#             spacing=dp(10)
#         )

#         title = Label(
#             text="آزمایش رسم متن ترکیبی",
#             font_name="PersianFont",
#             font_direction="rtl",
#             font_script_name="Arab",
#             text_provider="sdl3",
#             font_size=sp(23),
#             size_hint_y=None,
#             height=dp(50)
#         )

#         root.add_widget(title)

#         scroll = ScrollView()

#         content = BoxLayout(
#             orientation="vertical",
#             spacing=dp(22),
#             size_hint_y=None
#         )

#         content.bind(
#             minimum_height=content.setter("height")
#         )

#         samples = [
#             "سلام",
#             "Hello",
#             "سلام Kivy",
#             "سhelloلام",
#             "Python 3.13 را امتحان می\u200cکنیم!",
#             "abc (سلام) 123"
#         ]

#         for index, sample in enumerate(samples):

#             base, visual, runs = analyze_bidi(sample)

#             header = Label(
#                 text=f"Test {index + 1} | {sample!r}",
#                 font_size=sp(13),
#                 font_name="PersianFont",
#                 size_hint_y=None,
#                 height=dp(27),
#                 halign="left"
#             )

#             content.add_widget(header)

#             preview = BidiPreview(sample)

#             content.add_widget(preview)

#         scroll.add_widget(content)

#         root.add_widget(scroll)

#         return root


# if __name__ == "__main__":
#     BidiTestApp().run()
