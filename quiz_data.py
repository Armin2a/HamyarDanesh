
import json
import os

from kivy.app import App
from kivy.network.urlrequest import UrlRequest


# آدرس مستقیم فایل quiz.json روی سرور
QUIZ_URL = "https://api.jsonbin.io/v3/b/6ad4e1fcac6210605a3c6496/latest"


def get_paths():
    """ساخت مسیر فایل اولیه و فایل کش."""

    app = App.get_running_app()

    assets_path = os.path.join(
        app.directory,
        "assets",
        "quiz.json"
    )

    cache_path = os.path.join(
        app.user_data_dir,
        "quiz_cache.json"
    )

    return assets_path, cache_path


def load_quiz():
    """
    اولویت خواندن:
    1. کش ذخیره‌شده
    2. فایل اولیه assets/quiz.json
    """

    assets_path, cache_path = get_paths()

    for path in (cache_path, assets_path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, (dict, list)):
                raise ValueError("ساختار JSON معتبر نیست")

            return data

        except (OSError, ValueError, TypeError) as error:
            print(f"خطا در خواندن {path}: {error}")

    return None


def update_quiz(on_complete=None):
    """
    دریافت نسخه جدید هنگام اجرای برنامه.
    on_complete در پایان درخواست فراخوانی می‌شود.
    """

    _, cache_path = get_paths()

    def finish(success, data=None):
        if on_complete is not None:
            on_complete(success, data)

    def on_success(request, data):
        try:
            if not isinstance(data, (dict, list)):
                raise ValueError("ساختار JSON معتبر نیست")

            # ذخیره در فایل موقت
            temp_path = cache_path + ".tmp"

            with open(
                temp_path, "w", encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            # فقط پس از نوشتن موفق، کش قبلی را جایگزین کن
            os.replace(temp_path, cache_path)

            print("فایل آزمون به‌روز شد")
            finish(True, data)

        except (OSError, ValueError, TypeError) as error:
            print("خطا در ذخیره فایل آزمون:", error)
            finish(False, None)

    def on_failure(request, result):
        print("سرور پاسخ موفق نداد:", result)
        finish(False, None)

    def on_error(request, error):
        print("خطای ارتباط با سرور:", error)
        finish(False, None)

    try:
        UrlRequest(
            QUIZ_URL,
            on_success=on_success,
            on_failure=on_failure,
            on_error=on_error,
            timeout=8,
            req_headers={
                'X-Access-Key': '$2a$10$kv7dz8XaoEE1EwWaPHdeBuEpcGwGrtcU8M17P.SI3E//JMWJN7dze'
            }
        )

    except Exception as error:
        print("شروع درخواست ناموفق بود:", error)
        finish(False, None)
