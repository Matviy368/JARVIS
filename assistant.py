import datetime
import os
import platform
import subprocess
import webbrowser

SYSTEM_PROMPT = (
    "Ты JARVIS — полезный, спокойный и вежливый настольный помощник. "
    "Отвечай по-русски, если пользователь не попросил другой язык. "
    "Пиши понятно и по делу. Ты не управляешь компьютером автоматически: "
    "не утверждай, что открыл программу или изменил файлы, если это не было "
    "выполнено отдельной локальной командой."
)

class JarvisAssistant:
    def __init__(self, config):
        self.config = config
        self.engine = None
        self.history = []
        self._init_voice()

    def update_config(self, config):
        self.config = config
        self.engine = None
        self._init_voice()

    def _init_voice(self):
        if not self.config.get("voice_output", True):
            return
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", int(self.config.get("voice_rate", 175)))
            self.engine.setProperty("volume", 0.9)
        except Exception:
            self.engine = None

    def speak(self, text):
        if self.engine and text:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass

    def _api_key(self):
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if key:
            return key
        try:
            import keyring
            return (keyring.get_password("JARVIS-PC", "openai_api_key") or "").strip()
        except Exception:
            return ""

    def status_text(self):
        if self._api_key():
            return f"OpenAI API: ключ найден • модель: {self.config.get('model', 'gpt-5.5')}"
        return "OpenAI API: ключ не задан. Открой ⚙ и добавь свой API key."

    def listen_and_handle(self):
        try:
            import speech_recognition as sr
        except ImportError:
            return "Для ввода голосом установи requirements-voice.txt. Текстовый чат уже работает."
        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=7, phrase_time_limit=12)
            phrase = recognizer.recognize_google(audio, language=self.config.get("language", "ru-RU"))
        except sr.WaitTimeoutError:
            return "Я не услышал команду. Нажми «Слушать» и попробуй ещё раз."
        except sr.UnknownValueError:
            return "Не удалось распознать речь. Попробуй ещё раз."
        except sr.RequestError:
            return "Сервис распознавания речи недоступен. Проверь интернет."
        except OSError as exc:
            return f"Не удалось открыть микрофон: {exc}"
        return self.handle(phrase)

    def handle(self, text):
        q = text.strip()
        low = q.lower()
        if not q:
            return "Напиши сообщение, и я отвечу."
        if "время" in low and len(low) < 60:
            return "Сейчас " + datetime.datetime.now().strftime("%H:%M")
        if ("дата" in low or "число" in low) and len(low) < 60:
            return "Сегодня " + datetime.datetime.now().strftime("%d.%m.%Y")
        if "открой youtube" in low or "открой ютуб" in low:
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube."
        if "открой google" in low or "открой гугл" in low:
            webbrowser.open("https://www.google.com")
            return "Открываю Google."
        if "открой блокнот" in low and platform.system() == "Windows":
            subprocess.Popen(["notepad.exe"])
            return "Открываю Блокнот."
        if "открой калькулятор" in low and platform.system() == "Windows":
            subprocess.Popen(["calc.exe"])
            return "Открываю калькулятор."
        key = self._api_key()
        if not key:
            return "Сначала добавь OpenAI API key в настройках ⚙. Ключ создаётся в кабинете OpenAI API."
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key, timeout=45.0, max_retries=2)
            messages = self.history[-12:] + [{"role": "user", "content": q}]
            response = client.responses.create(
                model=self.config.get("model", "gpt-5.5"),
                instructions=SYSTEM_PROMPT,
                input=messages,
            )
            answer = (response.output_text or "").strip()
            if not answer:
                return "API вернул пустой ответ. Попробуй сформулировать вопрос иначе."
            self.history = messages + [{"role": "assistant", "content": answer}]
            self.history = self.history[-14:]
            return answer
        except ImportError:
            return "Не найдена библиотека OpenAI. Переустанови приложение или зависимости."
        except Exception as exc:
            name = type(exc).__name__
            if name == "AuthenticationError":
                return "OpenAI не принял API key. Проверь ключ в настройках."
            if name == "RateLimitError":
                return "Лимит API или баланс исчерпан. Проверь состояние проекта в кабинете API."
            if name == "APIConnectionError":
                return "Не удалось подключиться к OpenAI. Проверь интернет."
            return f"Ошибка OpenAI API ({name}): {exc}"
