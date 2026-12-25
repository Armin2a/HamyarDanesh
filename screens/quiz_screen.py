from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivy.clock import Clock

class QuizScreen(MDScreen):
    questions = []  # لیست سوالات
    answers = []    # لیست پاسخ‌های کاربر
    index = 0       # شماره سوال فعلی
    qlen = 0        # تعداد سوالات

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = MDApp.get_running_app()
        self.questions = []
        self.answers = []
        self.index = 0
        self.qlen = 0

    def go_back(self):
        if self.manager:
            self.manager.current = "home"

    def display_question(self):
        """نمایش سوال و گزینه‌های مربوط به ایندکس فعلی"""
        if 0 <= self.index < self.qlen:
            q_data = self.questions["questions"][self.index]
            print(q_data["question"])
            self.ids.question.text = self.app.persian_multiline(
                q_data["question"],
                self.ids.question.width,
                self.ids.question.font_size,
                self.ids.question.font_name
            )
            self.ids.l1.text = self.app.persian_multiline(
                q_data["options"][0],
                self.ids.l1.width,
                self.ids.l1.font_size,
                self.ids.l1.font_name
            )

            self.ids.l2.text = self.app.persian_multiline(
                q_data["options"][1],
                self.ids.l2.width,
                self.ids.l2.font_size,
                self.ids.l2.font_name
            )

            self.ids.l3.text = self.app.persian_multiline(
                q_data["options"][2],
                self.ids.l3.width,
                self.ids.l3.font_size,
                self.ids.l3.font_name
            )

            self.ids.l4.text = self.app.persian_multiline(
                q_data["options"][3],
                self.ids.l4.width,
                self.ids.l4.font_size,
                self.ids.l4.font_name
            )
            
            # غیرفعال کردن چک‌باکس‌ها
            self.ids.c1.active = False
            self.ids.c2.active = False
            self.ids.c3.active = False
            self.ids.c4.active = False
            self.ids.submit.disabled = True

    def add_answer(self):
        if self.index >= self.qlen:
            return
        
        # تشخیص گزینه انتخاب شده
        answer = None
        if self.ids.c1.active:
            answer = 0
        elif self.ids.c2.active:
            answer = 1
        elif self.ids.c3.active:
            answer = 2
        elif self.ids.c4.active:
            answer = 3
        
        if answer is not None:
            # ذخیره پاسخ
            self.answers.append({
                'question_index': self.index,
                'answer': answer,
                'correct': self.questions["questions"][self.index].get('correct', -1)
            })
        
        self.index += 1
        if self.index < self.qlen:
            self.display_question()
        else:
            # پایان آزمون
            print("آزمون تمام شد!")
            correct_count = sum(1 for a in self.answers if a['answer'] == a['correct'])
            print(f"نمره شما: {correct_count} از {self.qlen}")
            self.manager.get_screen("end_quiz").set_score({'correct':correct_count, 'len':self.qlen})
            self.manager.current = "end_quiz"


    def check_inputs(self):
        """فعال/غیرفعال کردن دکمه ارسال بر اساس انتخاب کاربر"""
        has_checked = (self.ids.c1.active or self.ids.c2.active or
                       self.ids.c3.active or self.ids.c4.active)
        self.ids.submit.disabled = not has_checked

    def set_questions(self, fname):
        """بارگذاری فایل JSON و شروع آزمون"""
        data = self.app.data_base.files
        for i in data:
            if i["code"] == fname:
                self.questions = i["value"]
        
        self.qlen = len(self.questions["questions"])
        self.index = 0
        self.answers = []
        Clock.schedule_once(lambda dt: self.display_question(), 0)