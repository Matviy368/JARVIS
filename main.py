import threading
import tkinter as tk
from tkinter import scrolledtext
from assistant import JarvisAssistant
from config import load_config, save_config

BG, PANEL, CYAN = "#07111f", "#0d1c2d", "#56e5ff"

class App:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.bot = JarvisAssistant(self.cfg)
        self.busy = False
        root.title("J.A.R.V.I.S. — Desktop Assistant")
        root.geometry("900x650")
        root.minsize(680, 480)
        root.configure(bg=BG)
        self.build()
        self.add("JARVIS", "Система готова. Напиши команду или нажми «Слушать».")
    def build(self):
        head = tk.Frame(self.root, bg=PANEL, padx=22, pady=16); head.pack(fill="x")
        tk.Label(head, text="◈ J.A.R.V.I.S.", bg=PANEL, fg=CYAN, font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(head, text="PERSONAL DESKTOP ASSISTANT", bg=PANEL, fg="#829bb5", font=("Segoe UI", 9)).pack(anchor="w")
        self.chat = scrolledtext.ScrolledText(self.root, bg="#091625", fg="#dceaf5", font=("Consolas", 11), relief="flat", padx=16, pady=14, wrap="word")
        self.chat.pack(fill="both", expand=True, padx=18, pady=16); self.chat.configure(state="disabled")
        bar = tk.Frame(self.root, bg=BG, padx=18); bar.pack(fill="x")
        self.entry = tk.Entry(bar, bg="#14263a", fg="white", insertbackground="white", relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=11, padx=(0,8)); self.entry.bind("<Return>", lambda e: self.send())
        tk.Button(bar, text="ОТПРАВИТЬ", command=self.send, bg="#087e9b", fg="white", relief="flat", padx=13, pady=10).pack(side="left", padx=3)
        tk.Button(bar, text="🎙 СЛУШАТЬ", command=self.listen, bg="#174b62", fg="white", relief="flat", padx=13, pady=10).pack(side="left", padx=3)
        tk.Button(bar, text="⚙", command=self.settings, bg="#1b2a3d", fg="white", relief="flat", padx=12, pady=9).pack(side="left", padx=3)
        tk.Label(self.root, text="Микрофон включается только после нажатия кнопки.", bg=BG, fg="#607b96", font=("Segoe UI", 8)).pack(pady=10)
    def add(self, who, msg):
        def ui():
            self.chat.configure(state="normal"); self.chat.insert("end", f"{who}  ›  {msg}\n\n"); self.chat.see("end"); self.chat.configure(state="disabled")
        self.root.after(0, ui)
    def send(self):
        q = self.entry.get().strip()
        if not q or self.busy: return
        self.entry.delete(0, "end"); self.add("ТЫ", q); self.run(lambda: self.bot.handle(q))
    def listen(self):
        if not self.busy: self.add("SYSTEM", "Слушаю одну команду…"); self.run(self.bot.listen_and_handle)
    def run(self, fn):
        self.busy = True
        def worker():
            try:
                answer = fn(); self.add("JARVIS", answer); self.bot.speak(answer)
            except Exception as exc: self.add("ERROR", str(exc))
            finally: self.root.after(0, lambda: setattr(self, "busy", False))
        threading.Thread(target=worker, daemon=True).start()
    def settings(self):
        win = tk.Toplevel(self.root); win.title("Настройки"); win.geometry("390x260"); win.configure(bg=PANEL); win.resizable(False, False)
        voice = tk.BooleanVar(value=self.cfg.get("voice_output", True)); ai = tk.BooleanVar(value=self.cfg.get("ollama_enabled", False))
        tk.Label(win, text="НАСТРОЙКИ JARVIS", bg=PANEL, fg=CYAN, font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=20, pady=15)
        tk.Checkbutton(win, text="Голосовые ответы", variable=voice, bg=PANEL, fg="white", selectcolor="#183149").pack(anchor="w", padx=20, pady=6)
        tk.Checkbutton(win, text="Локальный ИИ Ollama", variable=ai, bg=PANEL, fg="white", selectcolor="#183149").pack(anchor="w", padx=20, pady=6)
        model = tk.Entry(win, bg="#14263a", fg="white", insertbackground="white", relief="flat"); model.pack(fill="x", padx=20, pady=8); model.insert(0, self.cfg.get("ollama_model", "llama3.2"))
        def save():
            self.cfg.update(voice_output=voice.get(), ollama_enabled=ai.get(), ollama_model=model.get().strip() or "llama3.2")
            save_config(self.cfg); self.bot.update_config(self.cfg); win.destroy(); self.add("SYSTEM", "Настройки сохранены.")
        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="#087e9b", fg="white", relief="flat", padx=16, pady=8).pack(anchor="e", padx=20, pady=12)

if __name__ == "__main__":
    root = tk.Tk(); App(root); root.mainloop()
