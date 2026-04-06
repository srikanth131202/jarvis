# 🤖 J.A.R.V.I.S. — AI Voice Assistant

> **Just A Rather Very Intelligent System**  
> A Python-based voice assistant powered by Claude AI, modeled after Iron Man's Jarvis.

---

## ✨ Features

**Core Capabilities:**
- 🎤 **Voice Interaction** — Speech-to-Text (STT) + Text-to-Speech (TTS)
- 🧠 **Claude AI Backend** — Natural language understanding and responses
- 💻 **System Control** — Launch apps, manage files, control volume, shutdown/restart
- 🌐 **Web Search** — Open browser searches on demand
- ⏰ **Reminders** — Schedule time-based notifications
- 🔌 **Plugin System** — Extensible architecture with auto-loaded plugins
- 🌐 **Web Dashboard** — Real-time HUD at `http://localhost:5000`
- 🎯 **Multiple I/O Modes** — Voice, Text, Web Dashboard

**Built-in Plugins:**
- 🌤️ **Weather** — Real-time weather (Open-Meteo, no API key needed)
- 📰 **News** — Top news headlines (NewsAPI or BBC RSS fallback)
- 😄 **Fun** — Jokes, motivational quotes, entertainment
- 🧮 **Math** — Safe expression evaluation
- 🖥️ **System Monitor** — CPU, RAM, Disk, Battery tracking

---

## 📁 Project Structure

```
jarvis/
├── main.py                      # Entry point (handles --text, --text --web, voice)
├── config.py                    # All settings in one place
├── requirements.txt             # Python dependencies
│
├── core/                        # Core modules
│   ├── __init__.py
│   ├── ai.py                    # 🧠 Claude AI engine
│   ├── voice.py                 # 🎤 Speech-to-Text & Text-to-Speech
│   ├── executor.py              # ⚙️ Command router & executor
│   └── assistant.py             # 🎯 Main orchestrator
│
├── commands/                    # System command handlers
│   ├── __init__.py
│   ├── system_cmds.py           # 💻 Open apps, shutdown, volume
│   ├── file_cmds.py             # 📂 Create, delete, search files
│   ├── web_cmds.py              # 🌐 Web search & URL opening
│   └── remind_cmds.py           # ⏰ Reminder scheduling
│
├── plugins/                     # Auto-loadable plugins
│   ├── __init__.py
│   ├── plugin_base.py           # 📦 Plugin base class
│   ├── plugin_loader.py         # 🔌 Dynamic plugin discovery
│   ├── weather_plugin.py        # 🌤️ Weather service
│   ├── news_plugin.py           # 📰 News headlines
│   ├── fun_plugin.py            # 😄 Jokes & quotes
│   └── sysmon_plugin.py         # 🖥️ System monitor
│
├── utils/                       # Utility modules
│   ├── __init__.py
│   └── logger.py                # 📋 Timestamped logging
│
├── web/                         # Web dashboard
│   ├── __init__.py
│   ├── dashboard.py             # 🌐 Flask + SocketIO server
│   └── templates/
│       └── dashboard.html       # 💎 Futuristic HUD interface
│
└── README.md                    # This file
```

---

## ⚡ Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Linux/macOS** (for PyAudio):
```bash
# Ubuntu/Debian
sudo apt install portaudio19-dev

# macOS
brew install portaudio
```

### 2. Set Your API Key

```bash
# Linux / macOS
export ANTHROPIC_API_KEY="sk-ant-..."

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Run Jarvis

```bash
# Voice mode (requires microphone)
python main.py

# Text mode (keyboard input — great for testing)
python main.py --text

# Text mode WITH web dashboard
python main.py --text --web
```

Then open **http://localhost:5000** to access the HUD.

---

## 🎤 Voice Commands

| You say…                            | Jarvis does…                      |
|-------------------------------------|-----------------------------------|
| "Open Chrome"                       | Launches Chrome browser           |
| "Open VS Code"                      | Launches Visual Studio Code       |
| "Search for Python best practices" | Opens Google search               |
| "Set volume to 75"                  | Adjusts system volume             |
| "Create a file notes.txt"           | Creates the file                  |
| "Remind me to drink water in 30 min"| Sets a timed reminder             |
| "Shutdown the system"               | Initiates system shutdown         |
| "What is the speed of light?"       | Answers via Claude AI             |
| "Tell me a joke"                    | Tells a joke (Fun plugin)         |
| "What's the weather?"               | Current weather (Weather plugin)  |
| "Top news headlines"                | News headlines (News plugin)      |
| "System status"                     | CPU, RAM, disk, battery info      |
| "Calculate 42 times 3"              | Evaluates math expressions        |

---

## ⚙️ Configuration (`config.py`)

Core settings:

| Setting            | Default         | Description                        |
|--------------------|-----------------|-----------------------------------|
| `JARVIS_NAME`      | `"Jarvis"`      | Assistant's name                  |
| `USER_NAME`        | `"Sir"`         | How Jarvis addresses you          |
| `AI_MODEL`         | Sonnet 4        | Claude model to use               |
| `TTS_RATE`         | `175`           | Speech speed (words/min)          |
| `WAKE_WORD`        | `"jarvis"`      | Voice activation phrase           |
| `WAKE_WORD_ENABLED`| `True`          | Require wake word                 |
| `STT_LANGUAGE`     | `"en-US"`       | Speech recognition language       |
| `SAFE_MODE`        | `True`          | Confirm destructive actions       |
| `LOG_ENABLED`      | `True`          | Write logs to file                |

---

## 🔌 Plugin System

### Creating a Custom Plugin

Plugins are auto-discovered from the `plugins/` directory. Just create a new `.py` file:

```python
# plugins/my_plugin.py
from plugins.plugin_base import JarvisPlugin, PluginResult

class MyPlugin(JarvisPlugin):
    name        = "myfeature"
    description = "Does something cool"
    triggers    = ["hello", "hi", "greet"]
    version     = "1.0.0"
    author      = "You"

    def handle(self, user_input: str, params: dict) -> PluginResult:
        speech = "Hello there, Sir!"
        return PluginResult(speech=speech, data={"greeting": True})
```

**That's it!** Jarvis auto-loads it on startup. No registration needed.

---

## 🌐 Web Dashboard

Access the futuristic HUD at **http://localhost:5000** when running with `--web` flag.

**Features:**
- 📊 Real-time system resource gauges (CPU, RAM, Disk, Battery)
- 💬 Live chat log of commands & responses
- 📰 Weather widget + environment data
- 🔌 Active plugins list
- ⌨️ Command input terminal
- 🎯 Quick command buttons
- 📡 Real-time updates via WebSocket

---

## 🧠 How It Works

### Command Flow

```
User Input (voice/text/web)
            ↓
    [VoiceEngine] → STT
            ↓
    [AIEngine] → Claude API
            ↓
    JSON response: { "speech": "...", "command": {...} }
            ↓
    [CommandExecutor] → Route to handler
            ↓
Result → Speak + Dashboard update
```

### Plugin Dispatch

If user input matches a plugin's triggers, the plugin handles it first.  
Otherwise, the AI engine processes the request.

---

## 🛠️ Troubleshooting

**"PyAudio not installed"**
```bash
# Install portaudio first, then:
pip install PyAudio
```

**"ANTHROPIC_API_KEY not set"**
- Set the environment variable before running
- Or edit `config.py` to add your key directly (not recommended for security)

**"Speech recognition not working"**
- Check your microphone is connected and recognized
- Try `--text` mode first for testing
- Ensure internet for Google Speech Recognition service

**"Dashboard won't start"**
```bash
pip install flask flask-socketio python-socketio
```

**Port 5000 already in use**
- Change port in `web/dashboard.py` line with `.start(port=5001)`

---

## 📦 Dependencies

See `requirements.txt`:

```
anthropic>=0.25.0      # Claude AI
pyttsx3>=2.90          # Text-to-speech
SpeechRecognition>=3.10.0  # Speech recognition
PyAudio>=0.2.13        # Microphone input
flask>=3.0.0           # Web dashboard
flask-socketio>=5.3.0  # WebSocket for real-time updates
eventlet>=0.35.0       # Async support
psutil>=5.9.0          # System monitoring
requests>=2.31.0       # HTTP requests (plugins)
```

---

## 🚀 Advanced Usage

### Text Mode with Full Features

```bash
python main.py --text --web
```

Then interact via keyboard in terminal AND web dashboard simultaneously.

### Standalone Dashboard

```bash
# Start only the dashboard (without voice/AI)
python web/dashboard.py

# Then run Jarvis in another terminal
python main.py --text
```

### Custom AI Model

Edit `config.py`:
```python
AI_MODEL = "claude-3-opus-20250219"  # Use Opus instead
```

### Disable Plugins

In `config.py`, modify plugin loading behavior, or:
```python
jarvis.plugins.disable("weather")
```

---

## 🔐 Security Notes

- **Never commit API keys** — use environment variables
- **SAFE_MODE** blocks destructive actions by default
- **Plugins** are loaded from local filesystem only
- **Math plugin** uses sandboxed `eval()` with whitelist
- **Web dashboard** listens on `0.0.0.0` — consider firewall

---

## 🎯 Roadmap

- [ ] Context-aware reminders with natural language parsing
- [ ] Multi-user support with voice biometrics
- [ ] Offline mode with quantized local AI models
- [ ] Mobile app integration (WebSocket proxy)
- [ ] Smart home automation (IoT device control)
- [ ] Custom voice synthesis models
- [ ] Conversation memory with long-term context
- [ ] Integration with calendar, email, Slack

---

## 🤝 Contributing

1. Create a new plugin in `plugins/`
2. Extend command handlers in `commands/`
3. Improve voice recognition or TTS
4. Write tests and documentation

---

## 📄 License

MIT License — Free to use, modify, and distribute.

---

## 🙏 Acknowledgments

- Inspired by **Iron Man's J.A.R.V.I.S**
- Powered by **Anthropic Claude AI**
- Built with **Python**, **Flask**, and **SocketIO**

---

**System is ready. Awaiting your command, Sir.**  
*Press Ctrl+C to exit gracefully.*
