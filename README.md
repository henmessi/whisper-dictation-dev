# 🎙️ Whisper Dictation (Development)

**Hebrew voice-to-text desktop app powered by OpenAI Whisper API**

> ⚠️ **Development Version** - This version contains experimental features and may be unstable.
> For the stable version, use [whisper-dictation](https://github.com/henmessi/whisper-dictation)

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-DEV-orange.svg)

[![Download](https://img.shields.io/badge/Download-Dev%20Release-orange?style=for-the-badge)](https://github.com/henmessi/whisper-dictation-dev/releases/latest)

</div>

## 📥 Quick Download

**[⬇️ Download Development Release](https://github.com/henmessi/whisper-dictation-dev/releases/latest)**

Or clone and install manually (see Installation below).

## Versions

| Version | Description | Download |
|---------|-------------|----------|
| **Stable** | Production-ready, tested | [Download](https://github.com/henmessi/whisper-dictation/releases/latest) |
| **Dev** (this) | Experimental features | [Download](https://github.com/henmessi/whisper-dictation-dev/releases/latest) |

## Features

- 🎤 **One-Click Recording** - Floating button stays on top of all windows
- 📋 **Auto-Copy to Clipboard** - Transcribed text copied automatically
- 🇮🇱 **Hebrew Optimized** - Excellent Hebrew language support
- 📊 **History Tracking** - All transcriptions saved in SQLite database
- 🔄 **Draggable Interface** - Move the button anywhere on screen
- 🚀 **Auto-Start** - Optional Windows startup integration

## Quick Start

### Prerequisites

- Windows 10/11
- Python 3.8+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

```bash
# Clone repository
git clone https://github.com/henmessi/whisper-dictation-dev.git
cd whisper-dictation-dev

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set API key
setx OPENAI_API_KEY "your-api-key-here"
```

**Important:** Restart your terminal after setting the API key.

### Run

```bash
pythonw whisper_dictation.py
```

The floating microphone button will appear on your screen (orange icon indicates dev version).

## Usage

1. **Click** the button 🎙️ to start recording (turns red 🔴)
2. **Speak** your message
3. **Click again** to stop recording
4. **Wait** for transcription ⏳
5. **Paste** with `Ctrl+V` ✅

> **Tip:** Right-click the button for options (History, Auto-Start, Exit)

## Documentation

- 📖 [Setup Guide](docs/SETUP.md) - Detailed installation instructions
- 📘 [Usage Guide](docs/USAGE.md) - Complete feature walkthrough
- 🔧 [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues & solutions
- 🗺️ [Roadmap](docs/ROADMAP.md) - Planned features & improvements
- 👨‍💻 [Development Guide](docs/DEVELOPMENT.md) - Contributing guidelines

## Project Structure

```
whisper-dictation-dev/
├── whisper_dictation.py    # Main application
├── whisper_engine.py        # OpenAI Whisper integration
├── audio_recorder.py        # Audio capture
├── history_db.py            # SQLite database manager
├── config.py                # Configuration settings
└── assets/                  # Icons and resources
    └── app-dev.ico          # Orange dev icon
```

## Configuration

Edit [`config.py`](config.py) to customize:

```python
WHISPER_MODEL_SIZE = "base"  # Model: tiny, base, small, medium, large
WHISPER_LANGUAGE = "he"      # Language: he, en, None (auto-detect)
MAX_RECORDING_TIME = 300     # Max recording duration (seconds)
```

## Cost Estimate

OpenAI Whisper API pricing: **$0.006 per minute**

Example: 100 recordings × 30 seconds = 50 minutes = **$0.30**

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

[MIT License](LICENSE.txt)

## Support

- 🐛 [Report Issues](https://github.com/henmessi/whisper-dictation-dev/issues)
- 💬 [Discussions](https://github.com/henmessi/whisper-dictation-dev/discussions)

---

**Built with** ❤️ **using** [Claude Code](https://claude.com/claude-code)
