# Development Guide

Guidelines for developing and contributing to Whisper Dictation.

## Project Structure

```
whisper-dictation/
├── whisper_dictation.py    # Main application & UI
├── whisper_engine.py        # OpenAI Whisper API integration
├── audio_recorder.py        # Audio capture functionality
├── history_db.py            # SQLite database manager
├── history_viewer.py        # History window UI
├── settings_dialog.py       # Settings UI
├── sound_manager.py         # Audio playback
├── config.py                # Configuration settings
├── config_manager.py        # Config file management
├── autostart.py             # Windows startup integration
├── requirements.txt         # Python dependencies
├── assets/                  # Icons and resources
│   ├── app.ico
│   └── recording.ico
├── docs/                    # Documentation
└── .github/workflows/       # CI/CD pipeline
```

## Development Setup

### 1. Clone and Install

```bash
git clone https://github.com/henmessi/whisper-dictation.git
cd whisper-dictation

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Set API Key

```bash
setx OPENAI_API_KEY "your-api-key-here"
```

### 3. Run in Debug Mode

```bash
python whisper_dictation.py
```

Use `python` (not `pythonw`) to see console output and errors.

## Architecture

### Main Components

**whisper_dictation.py** - Main application
- `FloatingButton` class - Main UI widget
- Event handling (click, drag, menu)
- Transcription thread management

**whisper_engine.py** - API integration
- `WhisperEngine` class
- Handles API calls to OpenAI
- Audio file processing

**audio_recorder.py** - Recording
- `AudioRecorder` class
- Uses sounddevice library
- Saves to WAV format

**history_db.py** - Database
- SQLite operations
- CRUD operations for transcriptions
- Schema management

### Threading Model

```
Main Thread (UI)
    ├─> Recording Thread (audio capture)
    └─> Transcription Thread (API call)
            └─> Callback to Main Thread (results)
```

**Important:** All UI updates must happen on the main thread.

### Event Flow

1. User clicks button
2. `on_button_click()` triggered
3. Start/stop recording
4. If stopping: Create transcription thread
5. `WhisperEngine.transcribe()` called
6. API returns result
7. `on_transcription_done()` updates UI
8. Text copied to clipboard

## Coding Standards

### Python Style

Follow PEP 8 with these specifics:

```python
# Class names: PascalCase
class FloatingButton(QMainWindow):
    pass

# Functions: snake_case
def on_button_click(self):
    pass

# Constants: UPPER_SNAKE_CASE
MAX_RECORDING_TIME = 300

# Private methods: leading underscore
def _update_ui_state(self):
    pass
```

### Type Hints

Use type hints for function signatures:

```python
def transcribe(self, audio_file_path: str) -> str:
    """Transcribe audio file using OpenAI Whisper API"""
    pass

def save_transcription(self, text: str, duration: float) -> int:
    """Save transcription to database, return ID"""
    pass
```

### Documentation

Use docstrings for all classes and functions:

```python
def process_audio(self, audio_data: bytes) -> str:
    """
    Process raw audio data and return transcription.

    Args:
        audio_data: Raw audio bytes from recording

    Returns:
        Transcribed text string

    Raises:
        APIError: If OpenAI API call fails
    """
    pass
```

## Development Workflow

### Before Adding Features

1. **Create commit** for current stable state
2. **Test** that everything works
3. **Create branch** for new feature:
   ```bash
   git checkout -b feature/auto-paste
   ```

### While Developing

1. **Change one file** at a time
2. **Test immediately** after each change
3. **Commit frequently** with clear messages
4. **If it breaks** - `git revert` immediately

### Testing Changes

```bash
# Run app
python whisper_dictation.py

# Test recording
# Test transcription
# Test UI interactions
# Test edge cases
```

### Debugging Tips

**Enable debug mode** in [config.py](../config.py):
```python
DEBUG_MODE = True
```

**Run with console output:**
```bash
python whisper_dictation.py
```

**Check logs:**
- Look in `logs/` directory
- Add print statements liberally
- Use Python debugger when needed

## Adding New Features

### Example: Adding a New Config Option

1. **Add to config.py:**
```python
# New feature settings
ENABLE_FEATURE_X = True
FEATURE_X_TIMEOUT = 5.0
```

2. **Use in code:**
```python
import config

if config.ENABLE_FEATURE_X:
    # Feature implementation
    pass
```

3. **Document in README:**
```markdown
### Configuration
- `ENABLE_FEATURE_X` - Enable feature X (default: True)
```

### Example: Adding API Integration

```python
# whisper_engine.py

def new_api_feature(self, param: str) -> dict:
    """
    Call new OpenAI API endpoint.

    Args:
        param: API parameter

    Returns:
        API response dictionary
    """
    try:
        response = self.client.new_endpoint.create(
            param=param
        )
        return response
    except Exception as e:
        print(f"API call failed: {e}")
        raise
```

## Testing Strategy

### Manual Testing Checklist

Before committing changes:

- [ ] App starts without errors
- [ ] Recording starts on click
- [ ] Recording stops on second click
- [ ] Transcription completes successfully
- [ ] Text copied to clipboard
- [ ] Button can be dragged
- [ ] History window opens
- [ ] Auto-start toggle works
- [ ] App exits cleanly

### Testing Edge Cases

- Long recordings (5+ minutes)
- Very short recordings (<1 second)
- Rapid start/stop clicks
- No internet connection
- Invalid API key
- Microphone not available
- Multiple instances running

### Platform Testing

Test on:
- Windows 10
- Windows 11
- Different screen resolutions
- Multiple monitors

## Git Workflow

### Branching Strategy

- `main` - Stable production code
- `dev` - Development branch
- `feature/*` - Feature branches

### Commit Messages

Use clear, descriptive messages:

```bash
# Good
git commit -m "Add auto-paste functionality using win32api"
git commit -m "Fix: Button disappearing after recording"
git commit -m "Update: Improve Hebrew transcription accuracy"

# Bad
git commit -m "fix"
git commit -m "update"
git commit -m "changes"
```

### Pull Request Process

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Push to GitHub
5. Create Pull Request
6. Wait for review
7. Address feedback
8. Merge to main

## Rollback Strategy

If a feature causes problems:

### Option 1: Disable via Config

```python
# config.py
ENABLE_NEW_FEATURE = False  # Disable problematic feature
```

### Option 2: Git Revert

```bash
git revert HEAD
git push origin main
```

### Option 3: Hotfix

Create hotfix branch:
```bash
git checkout -b hotfix/critical-bug
# Fix the bug
git commit -m "Hotfix: Fix critical bug in feature X"
git push origin hotfix/critical-bug
```

## CI/CD Pipeline

GitHub Actions automatically builds Windows executable on push:

See [.github/workflows/build.yml](../.github/workflows/build.yml)

**Triggers:**
- Push to `main` or `dev`
- Pull requests to `main`

**Output:**
- WhisperDictation.exe (Windows executable)
- Stored as artifact for 90 days

## Performance Optimization

### Audio File Size

Current: WAV files (~360KB for 30s)

Optimization: MP3 compression (88% reduction)
```python
USE_MP3_COMPRESSION = True  # In config.py
```

### API Response Time

- Use smaller Whisper models for faster response
- Enable MP3 compression for faster uploads
- Consider caching for repeated phrases

### Memory Management

- Clean up temporary audio files
- Limit history database size
- Close threads properly

## Security Considerations

### API Key Protection

**Never commit API keys:**
- Use environment variables
- Add to .gitignore: `.env`, `credentials.json`

**Validate user input:**
```python
# Don't trust clipboard content
text = sanitize_input(clipboard_text)
```

### File System Access

**Sanitize file paths:**
```python
# Prevent directory traversal
safe_path = os.path.normpath(user_path)
```

## Common Issues

### Issue: Changes Not Taking Effect

**Solution:** Restart the app completely
```bash
# Kill any running instances
taskkill /F /IM pythonw.exe

# Run again
python whisper_dictation.py
```

### Issue: Database Locked

**Solution:** Close all app instances
```python
# Or add timeout
connection = sqlite3.connect('whisper_history.db', timeout=10.0)
```

### Issue: Import Errors After Changes

**Solution:** Reinstall dependencies
```bash
pip install -r requirements.txt --force-reinstall
```

## Resources

- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [sounddevice Docs](https://python-sounddevice.readthedocs.io/)
- [SQLite Python Guide](https://docs.python.org/3/library/sqlite3.html)

## Getting Help

- Check [Troubleshooting Guide](TROUBLESHOOTING.md)
- Search [GitHub Issues](https://github.com/henmessi/whisper-dictation/issues)
- Ask in [Discussions](https://github.com/henmessi/whisper-dictation/discussions)
