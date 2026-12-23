import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".jarvis_pc_config.json"
DEFAULTS = {
    "voice_output": True,
    "voice_rate": 175,
    "language": "ru-RU",
    "model": "gpt-5.5"
}

def load_config():
    try:
        saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return {**DEFAULTS, **saved}
    except (OSError, ValueError):
        return DEFAULTS.copy()

def save_config(config):
    CONFIG_PATH.write_text(
        json.dumps(config, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
