from pathlib import Path
import json

class DataBase:
    def __init__(self):
        self.files = None
        script_dir = Path(__file__).parent
        file_dir = script_dir / "assets" / "quiz.json"
        
        with open(file_dir, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.files = data
