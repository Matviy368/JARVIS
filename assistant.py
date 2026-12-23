import datetime, json, platform, subprocess, urllib.request, urllib.error, webbrowser

class JarvisAssistant:
    def __init__(self, config):
        self.config = config; self.engine = None; self._init_voice()
    def update_config(self, config):
        self.config = config; self.engine = None; self._init_voice()
    def _init_voice(self):
        if not self.config.get("voice_output", True): return
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", int(self.config.get("voice_rate", 175)))
            self.engine.setProperty("volume", 0.9)
        except Exception: self.engine = None
    def speak(self, text):
        if self.engine:
            try: self.engine.say(text); self.engine.runAndWait()
            except Exception: pass
    def listen_and_handle(self):
        try: import speech_recognition as sr
        except ImportError: return "Для микрофона установи зависимости из requirements-voice.txt."
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=7, phrase_time_limit=12)
        try: phrase = recognizer.recognize_google(audio, language=self.config.get("language", "ru-RU"))
        except sr.UnknownValueError: return "Не удалось распознать речь. Попробуй ещё раз."
        except sr.RequestError: return "Сервис распознавания речи недоступен. Проверь интернет."
        return self.handle(phrase)
    def handle(self, text):
        q = text.lower().strip()
        if any(x in q for x in ("привет", "здравствуй", "добрый день")): return "Здравствуйте. Я на связи. Чем могу помочь?"
        if "время" in q: return "Сейчас " + datetime.datetime.now().strftime("%H:%M")
        if "дата" in q or "число" in q: return "Сегодня " + datetime.datetime.now().strftime("%d.%m.%Y")
        if "открой youtube" in q or "открой ютуб" in q: webbrowser.open("https://www.youtube.com"); return "Открываю YouTube."
        if "открой google" in q or "открой гугл" in q: webbrowser.open("https://www.google.com"); return "Открываю Google."
        if "открой блокнот" in q and platform.system() == "Windows": subprocess.Popen(["notepad.exe"]); return "Открываю Блокнот."
        if "открой калькулятор" in q and platform.system() == "Windows": subprocess.Popen(["calc.exe"]); return "Открываю калькулятор."
        if q in ("помощь", "команды", "что умеешь"): return "Я умею сообщать время и дату, открывать Google, YouTube, Блокнот и калькулятор. Для свободного диалога включи Ollama в настройках."
        if self.config.get("ollama_enabled"):
            result = self.ask_ollama(text)
            return result or "Не удалось связаться с Ollama. Проверь, что она запущена и модель установлена."
        return "Пока я работаю в режиме команд. Для свободного диалога включи локальный ИИ Ollama в настройках."
    def ask_ollama(self, prompt):
        payload = json.dumps({"model": self.config.get("ollama_model", "llama3.2"), "stream": False, "messages": [{"role":"system","content":"Ты JARVIS, вежливый помощник. Отвечай по-русски. Не утверждай, что выполнил действие, если это не так."},{"role":"user","content":prompt}]}).encode()
        req = urllib.request.Request(self.config.get("ollama_url", "http://127.0.0.1:11434/api/chat"), data=payload, headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req, timeout=90) as response: data = json.loads(response.read().decode())
            return data.get("message", {}).get("content", "").strip()
        except (urllib.error.URLError, TimeoutError, ValueError, OSError): return None
