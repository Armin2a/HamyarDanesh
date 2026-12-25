from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivy.utils import get_color_from_hex
from kivy.clock import Clock

class DescriptiveQuestionsScreen(MDScreen):
    questions = []  # لیست سوالات
    answers = []    # لیست پاسخ های کاربر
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
        # self.ids.q1.text = self.app.persian_text(self.questions["questions"][self.index]["question"])
        question = self.questions["questions"][self.index]["question"]
        answer = self.questions["questions"][self.index]["answer"]

        Clock.schedule_once(
            lambda dt: self.update_question_text(question, answer),0
        )
        # self.ids.q1.text = self.app.persian_multiline(
        #     self.questions["questions"][self.index]["question"],
        #     self.ids.q1.width,
        #     self.ids.q1.font_size,
        #     self.ids.q1.font_name
        # )
        
        self.ids.ab1.height = 0
        self.ids.ab1.opacity = 0
        self.ids.ab1.disabled = True
    
    def update_question_text(self, question, answer):
        print("Label width:", self.ids.q1.width)

        self.ids.q1.text = self.app.persian_multiline(
            question,
            self.ids.q1.width,
            self.ids.q1.font_size,
            self.ids.q1.font_name
        )

        self.ids.a1.text = self.app.persian_multiline(
            answer,
            self.ids.a1.width,
            self.ids.a1.font_size,
            self.ids.a1.font_name
        )
        

    def next_question(self):
        self.index += 1
        if self.index == self.qlen :
            self.index = 0
        self.display_question()

    def prev_question(self):
        if self.index > 0:
            self.index -= 1
        self.display_question()
        
    def set_questions(self, fname):
        # بازکردن سوال ها از دیتابیس
        data = self.app.data_base.files
        for i in data:
            if i["code"] == fname:
                self.questions = i["value"]
        
        self.qlen = len(self.questions["questions"])
        self.index = 0
        self.answers = []
        print(self.questions)
        self.display_question()