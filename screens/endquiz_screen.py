from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp

class EndQuizScreen(MDScreen):
    score = {}
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = MDApp.get_running_app()
    def set_score(self, score):
        self.score = score
        self.ids.corrects.text = self.app.persian_text('جواب های درست : ' + str(self.score['correct']) + ' از ' + str(self.score['len']))
        self.ids.percent.text = self.app.persian_text('درصد جواب های درست : ' + str(self.score['correct']/self.score['len']*100) + '%')
    def go_back(self):
        if self.manager:
            self.manager.current = "home"
