import os
os.environ["KIVY_TEXT"] = "sdl3"

import unicodedata
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.metrics import dp, sp
from kivy.graphics import Color, Rectangle, Line

from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from bidi_layout import analyze_bidi


# =========================================
# 1. فونت
# =========================================

BASE_DIR = Path(__file__).resolve().parent
FONT_PATH = BASE_DIR / "assets" / "fonts" / "Vazir.ttf"

LabelBase.register(
    name="PersianFont",
    fn_regular=str(FONT_PATH)
)


# =========================================
# 2. تشخیص Script
# =========================================

def get_script(text, direction):

    for char in text:

        name = unicodedata.name(char, "")

        if "ARABIC" in name:
            return "Arab"

        if "LATIN" in name:
            return "Latn"

    return "Arab" if direction == "rtl" else "Latn"


# =========================================
# 3. نمایش چندبخشی متن
# =========================================

class BidiTextDisplay(FloatLayout):

    FONT_SIZE = sp(20)
    ROW_HEIGHT = dp(44)
    PADDING_X = dp(12)

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        self.current_text = ""
        self.base_direction = "rtl"

        self.caret_stops = []
        self.editor = None

        self._width_cache = {}

        # خطوط راهنمای مکان‌نما
        with self.canvas.after:

            self._caret_color = Color(
                0.1, 0.2, 0.85, 0
            )

            self._caret_line = Line(
                points=(0, 0, 0, 0),
                width=1.3
            )

        # تغییر اندازه یا موقعیت کادر
        self.bind(
            size=self._geometry_changed,
            pos=self._geometry_changed
        )

        # چشمک‌زدن مکان‌نما
        self._caret_focused = False
        self._caret_visible = True

        Clock.schedule_interval(
            self._blink_caret, 0.5
        )

    # -------------------------------------
    # اندازه‌گیری متن
    # -------------------------------------

    def measure_width(self, text, direction, script):

        if not text:
            return 0.0

        key = (
            text,
            direction,
            script,
            self.FONT_SIZE
        )

        if key in self._width_cache:
            return self._width_cache[key]

        probe = Label(
            text=text,

            font_name="PersianFont",
            font_size=self.FONT_SIZE,

            font_direction=direction,
            font_script_name=script,
            text_provider="sdl3",

            halign="left",
            valign="middle",

            padding=(0, 0),

            size_hint=(None, None)
        )

        probe.texture_update()

        width = float(probe.texture_size[0])

        self._width_cache[key] = width

        return width

    # -------------------------------------
    # تغییر اندازه کادر
    # -------------------------------------

    def _geometry_changed(self, *args):

        if self.width > 0 and self.height > 0:
            self.refresh_display()

    # -------------------------------------
    # دریافت متن جدید
    # -------------------------------------

    def set_text(self, text):

        if self.current_text == text:
            return

        self.current_text = text

        self.refresh_display()

    # -------------------------------------
    # ساخت مجدد نمایش
    # -------------------------------------

    def refresh_display(self, *args):

        self.clear_widgets()
        self.caret_stops.clear()

        text = self.current_text

        row_height = self.ROW_HEIGHT

        row_y = self.y + (
            self.height - row_height
        ) / 2

        # متن خالی
        if not text:

            self.base_direction = "rtl"

            hint = Label(
                text="متن را اینجا بنویسید...",

                font_name="PersianFont",
                font_size=self.FONT_SIZE,

                font_direction="rtl",
                font_script_name="Arab",
                text_provider="sdl3",

                halign="right",
                valign="middle",

                color=(0.5, 0.5, 0.5, 1),

                size_hint=(None, None),
                size=(
                    max(0, self.width - 2 * self.PADDING_X),
                    row_height
                )
            )

            hint.pos = (
                self.x + self.PADDING_X,
                row_y
            )

            self.add_widget(hint)

            self.caret_stops.append({
                "index": 0,
                "x": self.right - self.PADDING_X
            })

            self._schedule_caret()
            return

        # تحلیل Unicode BiDi
        base, visual_text, runs = analyze_bidi(text)

        self.base_direction = base

        entries = []

        # ساخت Label برای هر گروه
        for run in runs:

            segment_text = run["render_text"]

            if not segment_text:
                continue

            indices = run["logical_indices"]

            if len(indices) != len(segment_text):

                print(
                    "Warning: character/index mismatch:",
                    repr(segment_text),
                    indices
                )

                continue

            script = get_script(
                run["logical_text"],
                run["direction"]
            )

            segment = Label(
                text=segment_text,

                font_name="PersianFont",
                font_size=self.FONT_SIZE,

                font_direction=run["direction"],
                font_script_name=script,
                text_provider="sdl3",

                halign="left",
                valign="middle",

                padding=(0, 0),

                color=(0.08, 0.08, 0.08, 1),

                size_hint=(None, None)
            )

            segment.texture_update()

            width = float(segment.texture_size[0])

            segment.size = (
                width,
                row_height
            )

            entries.append({
                "run": run,
                "label": segment,
                "width": width,
                "script": script
            })

        total_width = sum(
            item["width"] for item in entries
        )

        # تعیین محل شروع ردیف
        if base == "rtl":

            x = (
                self.right
                - self.PADDING_X
                - total_width
            )

        else:

            x = self.x + self.PADDING_X

        # قرار دادن بخش‌ها از چپ به راست
        for item in entries:

            run = item["run"]
            segment = item["label"]

            width = item["width"]
            direction = run["direction"]
            script = item["script"]

            segment.pos = (x, row_y)

            self.add_widget(segment)

            render_text = run["render_text"]
            indices = run["logical_indices"]

            # ساخت موقعیت هر مرز بین کاراکترها
            for local_col in range(len(render_text) + 1):

                if local_col < len(indices):
                    logical_index = indices[local_col]
                else:
                    logical_index = indices[-1] + 1

                prefix = render_text[:local_col]

                prefix_width = self.measure_width(
                    prefix,
                    direction,
                    script
                )

                if direction == "rtl":

                    local_x = width - prefix_width

                else:

                    local_x = prefix_width

                local_x = max(
                    0,
                    min(width, local_x)
                )

                self.caret_stops.append({
                    "index": logical_index,
                    "x": x + local_x,
                    "direction": direction
                })

            x += width

        self._schedule_caret()

    # -------------------------------------
    # زمان‌بندی به‌روزرسانی مکان‌نما
    # -------------------------------------

    def _schedule_caret(self):

        Clock.schedule_once(
            lambda dt: self.sync_caret(),
            0
        )

    def sync_caret(self):

        if self.editor is None:
            return

        self.update_caret(
            self.editor.cursor_index(),
            self.editor._preferred_caret_x,
            self.editor.focus
        )

    # -------------------------------------
    # پیدا کردن مکان دیداری یک اندیس
    # -------------------------------------

    def stop_for_index(self, index, preferred_x=None):

        candidates = [
            stop for stop in self.caret_stops
            if stop["index"] == index
        ]

        if not candidates:

            if not self.caret_stops:
                return None

            return min(
                self.caret_stops,
                key=lambda stop: abs(stop["index"] - index)
            )

        if preferred_x is not None:

            return min(
                candidates,
                key=lambda stop: abs(
                    stop["x"] - preferred_x
                )
            )

        if self.base_direction == "rtl" and index == 0:
            return max(candidates, key=lambda stop: stop["x"])

        if (
            self.base_direction == "rtl"
            and index == len(self.current_text)
        ):
            return min(candidates, key=lambda stop: stop["x"])

        if self.base_direction == "ltr" and index == 0:
            return min(candidates, key=lambda stop: stop["x"])

        if (
            self.base_direction == "ltr"
            and index == len(self.current_text)
        ):
            return max(candidates, key=lambda stop: stop["x"])

        return candidates[0]

    # -------------------------------------
    # تبدیل کلیک به اندیس متن
    # -------------------------------------

    def pick_caret(self, x):

        if not self.caret_stops:
            return {
                "index": 0,
                "x": self.right - self.PADDING_X
            }

        return min(
            self.caret_stops,
            key=lambda stop: abs(stop["x"] - x)
        )

    # -------------------------------------
    # مرتب‌کردن مکان‌نماها از چپ به راست
    # -------------------------------------

    def get_visual_stops(self):

        unique = {}

        for stop in self.caret_stops:

            key = (
                round(stop["x"], 2),
                stop["index"]
            )

            unique[key] = stop

        return sorted(
            unique.values(),
            key=lambda stop: (
                stop["x"],
                stop["index"]
            )
        )

    # -------------------------------------
    # حرکت دیداری مکان‌نما
    # -------------------------------------

    def move_visual(
        self,
        current_index,
        preferred_x,
        action
    ):

        ordered = self.get_visual_stops()

        if not ordered:
            return None

        candidates = [
            stop for stop in ordered
            if stop["index"] == current_index
        ]

        if candidates:

            if preferred_x is not None:

                current = min(
                    candidates,
                    key=lambda stop: abs(
                        stop["x"] - preferred_x
                    )
                )

            else:

                current = self.stop_for_index(
                    current_index
                )

        else:

            current = self.stop_for_index(
                current_index,
                preferred_x
            )

        if current is None:
            return None

        current_position = next(
            (
                i for i, stop in enumerate(ordered)
                if (
                    stop["index"] == current["index"]
                    and abs(stop["x"] - current["x"]) < 0.01
                )
            ),
            None
        )

        if current_position is None:
            return None

        if action == "cursor_left":
            target_position = current_position - 1

        else:
            target_position = current_position + 1

        if not 0 <= target_position < len(ordered):
            return None

        return ordered[target_position]

    # -------------------------------------
    # رسم مکان‌نما
    # -------------------------------------

    def update_caret(
        self,
        index,
        preferred_x=None,
        focused=False
    ):

        self._caret_focused = focused
        self._caret_visible = True

        stop = self.stop_for_index(
            index,
            preferred_x
        )

        if stop is None:
            x = self.right - self.PADDING_X

        else:
            x = stop["x"]

        caret_height = min(
            dp(28),
            max(dp(5), self.height - dp(16))
        )

        y1 = self.center_y - caret_height / 2
        y2 = self.center_y + caret_height / 2

        self._caret_line.points = (
            x, y1,
            x, y2
        )

        self._apply_caret_visibility()

    def _apply_caret_visibility(self):

        alpha = (
            1
            if self._caret_focused and self._caret_visible
            else 0
        )

        self._caret_color.rgba = (
            0.08, 0.18, 0.85, alpha
        )

    def _blink_caret(self, dt):

        if not self._caret_focused:
            self._caret_visible = False

        else:
            self._caret_visible = not self._caret_visible

        self._apply_caret_visibility()


# =========================================
# 4. TextInput با مکان‌نمای سفارشی
# =========================================

class BidiEditor(TextInput):

    def __init__(self, bidi_display, **kwargs):

        self.bidi_display = bidi_display
        self._preferred_caret_x = None

        super().__init__(**kwargs)

        self.bind(
            text=self._on_text_change,
            cursor=self._on_cursor_change,
            focus=self._on_focus_change
        )

    # وقتی متن تغییر می‌کند
    def _on_text_change(self, instance, text):

        self.bidi_display.set_text(text)

        self._schedule_sync()

    # وقتی مکان‌نما تغییر می‌کند
    def _on_cursor_change(self, instance, cursor):

        self._schedule_sync()

    # وقتی فوکوس تغییر می‌کند
    def _on_focus_change(self, instance, focused):

        self.bidi_display.update_caret(
            self.cursor_index(),
            self._preferred_caret_x,
            focused
        )

    def _schedule_sync(self):

        Clock.schedule_once(
            lambda dt: self._sync_caret(),
            0
        )

    def _sync_caret(self):

        self.bidi_display.update_caret(
            self.cursor_index(),
            self._preferred_caret_x,
            self.focus
        )

    # -------------------------------------
    # کلیک ماوس
    # -------------------------------------

    def get_cursor_from_xy(self, x, y):

        stop = self.bidi_display.pick_caret(x)

        self._preferred_caret_x = stop["x"]

        return self.get_cursor_from_index(
            stop["index"]
        )

    # -------------------------------------
    # حرکت با کلیدهای جهت‌نما
    # -------------------------------------

    def do_cursor_movement(
        self,
        action,
        control=False,
        alt=False
    ):

        # کنترل + جهت‌نما و سایر حرکت‌ها را فعلاً
        # به رفتار اصلی Kivy می‌سپاریم.
        if (
            action not in ("cursor_left", "cursor_right")
            or control
            or alt
            or self._selection
        ):

            result = super().do_cursor_movement(
                action,
                control=control,
                alt=alt
            )

            self._preferred_caret_x = None

            self._schedule_sync()

            return result

        current_index = self.cursor_index()

        target = self.bidi_display.move_visual(
            current_index,
            self._preferred_caret_x,
            action
        )

        if target is None:
            return

        # به‌روزرسانی جایگاه دیداری
        self._preferred_caret_x = target["x"]

        # به‌روزرسانی اندیس منطقی
        self.cursor = self.get_cursor_from_index(
            target["index"]
        )

        self._trigger_update_graphics()

        self.bidi_display.update_caret(
            target["index"],
            target["x"],
            self.focus
        )


# =========================================
# 5. کادر ورودی
# =========================================

class BidiTextField(FloatLayout):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        self.size_hint_y = None
        self.height = dp(70)

        # پس‌زمینه کادر
        with self.canvas.before:

            Color(0.97, 0.97, 0.97, 1)

            self.bg = Rectangle(
                pos=self.pos,
                size=self.size
            )

            Color(0.5, 0.5, 0.5, 1)

            self.border = Line(
                rectangle=(
                    self.x,
                    self.y,
                    self.width,
                    self.height
                ),
                width=1
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background
        )

        # لایه نمایش متن
        self.display = BidiTextDisplay(
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0}
        )

        self.add_widget(self.display)

        # لایه دریافت ورودی
        self.editor = BidiEditor(
            bidi_display=self.display,

            text="",

            font_name="PersianFont",
            font_size=sp(20),

            multiline=False,

            padding=(dp(12), dp(12)),

            # متن و مکان‌نمای داخلی نامرئی
            foreground_color=(0, 0, 0, 0),
            cursor_color=(0, 0, 0, 0),
            selection_color=(0, 0, 0, 0),

            background_color=(0, 0, 0, 0),

            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0}
        )

        self.add_widget(self.editor)

        self.display.editor = self.editor

    def update_background(self, *args):

        self.bg.pos = self.pos
        self.bg.size = self.size

        self.border.rectangle = (
            self.x,
            self.y,
            self.width,
            self.height
        )


# =========================================
# 6. برنامه آزمایشی
# =========================================

class BidiTextFieldTest(App):

    def build(self):

        root = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(15)
        )

        title = Label(
            text="آزمایش مکان‌نمای فارسی و انگلیسی",

            font_name="PersianFont",
            font_size=sp(21),

            font_direction="rtl",
            font_script_name="Arab",
            text_provider="sdl3",

            size_hint_y=None,
            height=dp(50)
        )

        self.field = BidiTextField()

        self.raw_text = Label(
            text="متن اصلی: ''",
            font_size=sp(14),
            size_hint_y=0.35,
            halign="left",
            valign="top"
        )

        self.field.editor.bind(
            text=self.update_raw_text
        )

        root.add_widget(title)
        root.add_widget(self.field)
        root.add_widget(self.raw_text)

        return root

    def update_raw_text(self, instance, text):

        self.raw_text.text = (
            "Logical text:\n" + ascii(text)
        )


if __name__ == "__main__":
    BidiTextFieldTest().run()