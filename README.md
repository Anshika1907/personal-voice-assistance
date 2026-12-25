# JARVIS — Local Windows Voice Assistant

A fast, hybrid Windows voice assistant built with Python, combining **zero-latency local OS automation** with **Groq cloud AI** for speech recognition and reasoning.

## Features
- **Speech-to-Text (`audio.py`):** Groq Whisper (`whisper-large-v3-turbo` with automatic fallback to `whisper-large-v3`), 0.8s pre-roll buffer, and noise guards.
- **Neural Voice Output (`audio.py`):** Crisp British voice (`en-GB-RyanNeural`) via `edge-tts`, played locally with `sounddevice` and `soundfile`.
- **AI Brain with Memory (`llm.py`):** Powered by Groq (`openai/gpt-oss-20b`) with rolling 6-message conversation memory.
- **Windows Automation (`commands.py`):**
  - Open websites (WhatsApp, LeetCode, Gemini, ChatGPT, YouTube, GitHub) and apps (VS Code, IntelliJ IDEA auto-detect, Notepad, Calculator)
  - Read WhatsApp toast notifications via Windows Notification Listener (`winrt`)
  - Explain copied text/errors via clipboard reader (`Get-Clipboard`)
  - Volume controls, timestamped screenshots, lock screen, system stats (`psutil`), local JSON notes, and DuckDuckGo web search
- **One-Click Launcher:** Run standalone from Desktop using `start_jarvis.bat`.

## Setup
1. Clone the repo and create a virtual environment:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install groq edge-tts sounddevice soundfile numpy psutil ddgs python-dotenv winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.UI.Notifications winrt-Windows.UI.Notifications.Management winrt-Windows.ApplicationModel