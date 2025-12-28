# Usage Guide

Complete guide to using Whisper Dictation features.

## Basic Usage

### Recording

1. **Start Recording** - Click the microphone button 🎙️
   - Button turns red 🔴
   - Starts capturing audio

2. **Stop Recording** - Click again
   - Recording stops
   - Button shows loading animation ⏳

3. **Wait for Transcription**
   - Text is sent to OpenAI Whisper API
   - Processing takes 1-5 seconds

4. **Paste Text** - Press `Ctrl+V`
   - Text is automatically copied to clipboard
   - Paste anywhere you need it

### Moving the Button

**Drag** the button to any position on your screen:
- Click and hold on the button
- Move mouse more than 5 pixels
- Release to drop in new position

Position is remembered between sessions.

## Features

### History Viewer

Access all your transcriptions:

1. **Right-click** the microphone button
2. Select **"History"**
3. Browse, search, and copy previous transcriptions

**History Window:**
- View all transcriptions with timestamps
- Search by content
- Copy individual transcriptions
- Export history to CSV

### Auto-Start

Launch automatically with Windows:

1. **Right-click** the button
2. Select **"Auto-Start"**
3. Checkmark appears when enabled

**To disable:**
- Right-click and uncheck "Auto-Start"

### Right-Click Menu

- **History** - Open history viewer
- **Auto-Start** - Toggle startup with Windows
- **Exit** - Close the application

## Tips and Best Practices

### Recording Quality

- **Speak clearly** and at normal pace
- **Minimize background noise** for best results
- **Stay close to microphone** (30-60cm ideal)
- **Pause briefly** between sentences

### Language Detection

By default, the app is optimized for Hebrew:
- Hebrew text: Excellent accuracy
- English text: Good accuracy
- Mixed Hebrew/English: Works well

### Maximum Recording Time

Default limit: **5 minutes** (300 seconds)

To change: Edit [config.py](../config.py):
```python
MAX_RECORDING_TIME = 600  # 10 minutes
```

### API Costs

OpenAI Whisper pricing: **$0.006 per minute**

Examples:
- 30 seconds = $0.003
- 1 minute = $0.006
- 5 minutes = $0.03
- 100 recordings × 30s = $0.30

## Keyboard Shortcuts

- `Ctrl+V` - Paste transcribed text
- Right-click on button - Open menu

## Troubleshooting

### Text Not Copied

**Problem:** Nothing happens after transcription

**Solution:**
- Wait for green checkmark ✅
- Press `Ctrl+V` to paste
- Check clipboard: Open Notepad and paste

### Poor Transcription Quality

**Problem:** Text is inaccurate

**Solution:**
- Reduce background noise
- Speak more clearly
- Check microphone settings
- Try shorter recordings

### Button Disappeared

**Problem:** Can't find the button

**Solution:**
- Check if it's off-screen
- Restart the application:
  ```bash
  pythonw whisper_dictation.py
  ```

## Configuration Options

Edit [config.py](../config.py) for customization:

### Model Selection

```python
WHISPER_MODEL_SIZE = "base"  # Options: tiny, base, small, medium, large
```

**Model Comparison:**
- `tiny` - Fastest, lower accuracy
- `base` - Good balance (recommended)
- `small` - Better accuracy, slower
- `medium` - Very accurate, much slower
- `large` - Best accuracy, slowest

### Language Settings

```python
WHISPER_LANGUAGE = "he"  # Options: "he", "en", None
```

- `"he"` - Hebrew optimized (recommended)
- `"en"` - English only
- `None` - Auto-detect language

### Recording Settings

```python
SAMPLE_RATE = 16000           # Audio quality (Hz)
CHANNELS = 1                  # Mono audio
MAX_RECORDING_TIME = 300      # Max duration (seconds)
```

## Advanced Features

### Database Location

All transcriptions are stored in:
```
whisper_history.db
```

**Backup your history:**
```bash
copy whisper_history.db whisper_history_backup.db
```

### Debug Mode

Run with console output for troubleshooting:
```bash
python whisper_dictation.py
```

Enable debug logging in [config.py](../config.py):
```python
DEBUG_MODE = True
```

## Next Steps

- Check [Troubleshooting](TROUBLESHOOTING.md) for common issues
- See [Roadmap](ROADMAP.md) for upcoming features
- Read [Development Guide](DEVELOPMENT.md) to contribute
