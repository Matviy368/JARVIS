import json
from pathlib import Path
CONFIG_PATH = Path.home() / ".jarvis_pc_config.json"
DEFAULTS = {"voice_output": True, "voice_rate": 175, "language": "ru-RU", "ollama_enabled": False, "ollama_model": "llama3.2", "ollama_url": "http://127.0.0.1:11434/api/chat"}
def load_config():
    try: return {**DEFAULTS, **json.loads(CONFIG_PATH.read_text(encoding="utf-8"))}
    except (OSError, ValueError): return DEFAULTS.copy()
def save_config(config):
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
