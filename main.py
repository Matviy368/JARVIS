import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from assistant import JarvisAssistant
from config import load_config, save_config

BG, PANEL, CYAN = "#07111f", "#0d1c2d", "#56e5ff"

class App:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.bot = JarvisAssistant(self.cfg)
        self.busy = False
        root.title("J.A.R.V.I.S. — OpenAI Edition")
        root.geometry("940x680")
        root.minsize(700, 500)
        root.configure(bg=BG)
        self.build()
        self.add("JARVIS", "Система готова. Добавь OpenAI API key в настройках, чтобы начать разговор.")
        self.add("SYSTEM", self.bot.status_text())

    def build(self):
        head = tk.Frame(self.root, bg=PANEL, padx=22, pady=16); head.pack(fill="x")
        tk.Label(head, text="◈ J.A.R.V.I.S.", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(head, text="OPENAI API  /  PERSONAL DESKTOP ASSISTANT",
                 bg=PANEL, fg="#829bb5", font=("Segoe UI", 9)).pack(anchor="w")
        self.chat = scrolledtext.ScrolledText(self.root, bg="#091625", fg="#dceaf5",
            font=("Consolas", 11), relief="flat", padx=16, pady=14, wrap="word")
        self.chat.pack(fill="both", expand=True, padx=18, pady=16)
        self.chat.configure(state="disabled")
        self.chat.tag_config("jarvis", foreground=CYAN)
        self.chat.tag_config("you", foreground="#f5c46a")
        self.chat.tag_config("system", foreground="#829bb5")
        bar = tk.Frame(self.root, bg=BG, padx=18); bar.pack(fill="x")
        self.entry = tk.Entry(bar, bg="#14263a", fg="white", insertbackground="white",
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=11, padx=(0,8))
        self.entry.bind("<Return>", lambda _e: self.send())
        tk.Button(bar, text="ОТПРАВИТЬ", command=self.send, bg="#087e9b",
                  fg="white", relief="flat", padx=13, pady=10).pack(side="left", padx=3)
        tk.Button(bar, text="🎙 СЛУШАТЬ", command=self.listen, bg="#174b62",
                  fg="white", relief="flat", padx=13, pady=10).pack(side="left", padx=3)
        tk.Button(bar, text="⚙", command=self.settings, bg="#1b2a3d",
                  fg="white", relief="flat", padx=12, pady=9).pack(side="left", padx=3)
        tk.Label(self.root, text="API-запросы требуют интернет и могут расходовать баланс API.",
                 bg=BG, fg="#607b96", font=("Segoe UI", 8)).pack(pady=10)

    def add(self, who, msg):
        def ui():
            self.chat.configure(state="normal")
            tag = "jarvis" if who == "JARVIS" else "you" if who == "ТЫ" else "system"
            self.chat.insert("end", f"{who}  ›  ", tag)
            self.chat.insert("end", f"{msg}\n\n")
            self.chat.see("end"); self.chat.configure(state="disabled")
        self.root.after(0, ui)

    def send(self):
        q = self.entry.get().strip()
        if not q or self.busy: return
        self.entry.delete(0, "end")
        self.add("ТЫ", q)
        self.run(lambda: self.bot.handle(q))

    def listen(self):
        if not self.busy:
            self.add("SYSTEM", "Микрофон активен только для одной команды…")
            self.run(self.bot.listen_and_handle)

    def run(self, fn):
        self.busy = True
        def worker():
            try:
                answer = fn()
                self.add("JARVIS", answer)
                self.bot.speak(answer)
            except Exception as exc:
                self.add("SYSTEM", f"Ошибка: {exc}")
            finally:
                self.root.after(0, lambda: setattr(self, "busy", False))
        threading.Thread(target=worker, daemon=True).start()

    def settings(self):
        win = tk.Toplevel(self.root); win.title("Настройки JARVIS")
        win.geometry("480x340"); win.configure(bg=PANEL); win.resizable(False, False)
        tk.Label(win, text="OPENAI API", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=20, pady=(18,8))
        tk.Label(win, text="API key (сохраняется локально в Windows Credential Manager)",
                 bg=PANEL, fg="#b9cddd", font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        key_entry = tk.Entry(win, bg="#14263a", fg="white", insertbackground="white",
                             relief="flat", show="•")
        key_entry.pack(fill="x", padx=20, pady=(6,12), ipady=8)
        tk.Label(win, text="Модель OpenAI", bg=PANEL, fg="#b9cddd").pack(anchor="w", padx=20)
        model = tk.Entry(win, bg="#14263a", fg="white", insertbackground="white", relief="flat")
        model.pack(fill="x", padx=20, pady=(6,10), ipady=7)
        model.insert(0, self.cfg.get("model", "gpt-5.5"))
        voice = tk.BooleanVar(value=self.cfg.get("voice_output", True))
        tk.Checkbutton(win, text="Голосовые ответы (локальный голос Windows)",
            variable=voice, bg=PANEL, fg="white", selectcolor="#183149",
            activebackground=PANEL).pack(anchor="w", padx=20, pady=5)
        tk.Label(win, text="Ключ не добавляется в GitHub. Оставь поле пустым, чтобы не менять ключ.",
                 bg=PANEL, fg="#829bb5", wraplength=430, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=6)
        def save():
            new_key = key_entry.get().strip()
            if new_key:
                try:
                    import keyring
                    keyring.set_password("JARVIS-PC", "openai_api_key", new_key)
                except Exception as exc:
                    messagebox.showerror("Не удалось сохранить ключ",
                        "Windows Credential Manager недоступен. Установи keyring заново.\n\n" + str(exc),
                        parent=win)
                    return
            self.cfg["model"] = model.get().strip() or "gpt-5.5"
            self.cfg["voice_output"] = voice.get()
            save_config(self.cfg); self.bot.update_config(self.cfg)
            win.destroy(); self.add("SYSTEM", self.bot.status_text())
        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="#087e9b",
                  fg="white", relief="flat", padx=18, pady=9).pack(anchor="e", padx=20, pady=15)

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
