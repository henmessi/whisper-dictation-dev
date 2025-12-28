# Setup Guide

Complete installation instructions for Whisper Dictation.

## Prerequisites

- Windows 10/11
- Python 3.8 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/henmessi/whisper-dictation.git
cd whisper-dictation
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

**Method 1: Environment Variable (Recommended)**

```bash
setx OPENAI_API_KEY "your-api-key-here"
```

**Important:** Restart your terminal after setting the API key.

**Method 2: .env File**

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your-api-key-here
```

**Verify API Key:**

```bash
echo %OPENAI_API_KEY%
```

## Running the App

### Standard Mode

```bash
pythonw whisper_dictation.py
```

The floating microphone button will appear on your screen.

### Debug Mode

If you encounter issues, run with standard Python to see error messages:

```bash
python whisper_dictation.py
```

## Auto-Start on Windows

1. Right-click the microphone button
2. Select "Auto-Start"
3. The app will launch automatically when Windows starts

To disable:
1. Right-click the button
2. Uncheck "Auto-Start"

## Troubleshooting

### API Key Not Found

**Error:** `OpenAI API key not found`

**Solution:**
1. Verify the key is set: `echo %OPENAI_API_KEY%`
2. Restart your terminal/computer
3. Re-run `setx OPENAI_API_KEY "your-key"`

### Import Errors

**Error:** `ModuleNotFoundError: No module named 'PyQt6'`

**Solution:**
```bash
pip install -r requirements.txt
```

### Virtual Environment Issues

**Error:** Command not recognized

**Solution:**
Ensure virtual environment is activated:
```bash
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

## Configuration

Edit [config.py](../config.py) to customize:

```python
WHISPER_MODEL_SIZE = "base"  # tiny, base, small, medium, large
WHISPER_LANGUAGE = "he"      # he, en, None (auto-detect)
MAX_RECORDING_TIME = 300     # seconds
```

## Next Steps

- Read [Usage Guide](USAGE.md) for feature overview
- Check [Troubleshooting](TROUBLESHOOTING.md) if issues occur
