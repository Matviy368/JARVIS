# JARVIS PC

Windows desktop voice assistant starter. Python 3.11+, Tkinter UI, offline text-to-speech via pyttsx3, optional microphone input, and optional local Ollama chat.

## Run locally
- Install Python 3.11+.
- Run `run.bat` (or `python -m pip install -r requirements.txt && python main.py`).

## Build Windows EXE on GitHub
Open **Actions → Build JARVIS for Windows → Run workflow**. Download the `JARVIS-Windows` artifact from the completed run. The artifact is a ZIP containing `JARVIS.exe` and its runtime files.

## Voice input
Install optional packages from `requirements-voice.txt`. Speech recognition uses Google's online recognition service. The microphone is activated only when the Listen button is clicked.

## Local AI
Install Ollama and pull a model (e.g. `ollama pull llama3.2`). Enable Ollama in JARVIS settings. The app connects only to the local Ollama endpoint by default.

The assistant does not execute arbitrary shell commands from AI output.