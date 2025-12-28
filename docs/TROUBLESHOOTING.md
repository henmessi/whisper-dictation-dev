# Troubleshooting

Common issues and solutions for Whisper Dictation.

## Installation Issues

### API Key Not Found

**Error:** `OpenAI API key not found`

**Solution:**
1. Set the environment variable:
   ```bash
   setx OPENAI_API_KEY "your-api-key-here"
   ```
2. **Restart your terminal or computer**
3. Verify it's set:
   ```bash
   echo %OPENAI_API_KEY%
   ```

### Module Import Errors

**Error:** `ModuleNotFoundError: No module named 'PyQt6'`

**Solution:**
```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Virtual Environment Not Activating

**Error:** `venv\Scripts\activate : File cannot be loaded`

**Solution:**
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy RemoteSigned

# Then activate
venv\Scripts\activate
```

## Runtime Issues

### Button Disappeared After Recording

**Problem:** Microphone button vanishes after stopping recording

**Cause:** UI state management issue

**Solution:**
This was fixed in commit `56713a3`. Update to latest version:
```bash
git pull origin main
```

**Workaround:** Restart the application

### Cannot Drag the Button

**Problem:** Clicking the button only starts recording, can't move it

**Solution:**
Click and **hold**, then move mouse more than 5 pixels before releasing. The app distinguishes between:
- Short click = Start/stop recording
- Click + drag = Move button

### Focus Rectangle Around Button

**Problem:** Dotted outline appears after clicking

**Solution:**
This was fixed by adding `outline: none` to CSS. Update to latest version.

### Auto-Paste Not Working

**Status:** Known issue, partial fix in progress

**Problem:** Text is copied to clipboard but not pasted automatically

**Current Solution:**
- Text **is** copied successfully
- Press `Ctrl+V` manually to paste

**Why it happens:**
- Some applications don't respond to programmatic paste commands
- Focus may be on wrong window

**Temporary Workaround:**
After transcription completes, press `Ctrl+V` in your target application.

## Transcription Issues

### Poor Quality Transcription

**Problem:** Inaccurate text, wrong words

**Solutions:**
1. **Reduce background noise**
   - Close windows
   - Turn off fans/AC
   - Find quiet environment

2. **Improve microphone input**
   - Check Windows sound settings
   - Increase microphone volume
   - Use external microphone if available

3. **Adjust speaking style**
   - Speak clearly and naturally
   - Don't speak too fast
   - Pause between sentences

4. **Try different model** in [config.py](../config.py):
   ```python
   WHISPER_MODEL_SIZE = "small"  # Better accuracy than "base"
   ```

### Mixed Language Issues

**Problem:** English words in Hebrew speech are transcribed incorrectly

**Example:**
- Said: "תיקיית improvement"
- Got: "תיקיית אימפרובמנט"

**Solutions:**
1. Speak the English word more clearly
2. Enable custom vocabulary (planned feature)
3. Use GPT-4 post-processing (planned feature)

**Status:** Planned improvements in [Roadmap](ROADMAP.md)

### Incomplete Transcription

**Problem:** Recording cuts off mid-speech

**Cause:** Recording time limit reached

**Solution:**
Increase limit in [config.py](../config.py):
```python
MAX_RECORDING_TIME = 600  # 10 minutes instead of 5
```

## Network Issues

### Slow Transcription

**Problem:** Takes too long to get results

**Possible Causes:**
1. Slow internet connection
2. Large audio files
3. OpenAI API delays

**Solutions:**
1. **Enable MP3 compression** (planned):
   - Reduces file size by 88%
   - Faster uploads

2. **Use shorter recordings**
   - Break long dictation into smaller chunks

3. **Check internet speed**
   - Test at speedtest.net
   - Minimum recommended: 5 Mbps upload

### API Connection Failed

**Error:** `Failed to connect to OpenAI API`

**Solutions:**
1. Check internet connection
2. Verify API key is valid
3. Check OpenAI status: https://status.openai.com
4. Verify firewall isn't blocking the app

## Application Crashes

### App Crashes on Startup

**Debug Steps:**
1. Run with console output:
   ```bash
   python whisper_dictation.py
   ```
   (not `pythonw`)

2. Check error messages

3. Common fixes:
   - Reinstall dependencies
   - Delete `whisper_history.db` (backup first)
   - Check Python version (3.8+ required)

### App Freezes During Recording

**Problem:** UI becomes unresponsive

**Solutions:**
1. **Don't** exceed maximum recording time
2. Close other resource-heavy applications
3. Check available disk space
4. Restart the application

## Database Issues

### History Not Saving

**Problem:** Transcriptions don't appear in History

**Solutions:**
1. Check if `whisper_history.db` exists
2. Verify write permissions in app folder
3. Delete database to recreate:
   ```bash
   # Backup first!
   copy whisper_history.db whisper_history_backup.db
   del whisper_history.db
   ```

### Corrupted Database

**Error:** `DatabaseError` or `sqlite3.OperationalError`

**Solution:**
```bash
# Backup current database
copy whisper_history.db whisper_history_old.db

# Delete corrupted database
del whisper_history.db

# Restart app (new database will be created)
pythonw whisper_dictation.py
```

## Debug Mode

For detailed troubleshooting:

1. **Enable debug mode** in [config.py](../config.py):
   ```python
   DEBUG_MODE = True
   ```

2. **Run with console**:
   ```bash
   python whisper_dictation.py
   ```

3. **Check logs** in `logs/` folder

## Getting Help

If issues persist:

1. Check [GitHub Issues](https://github.com/henmessi/whisper-dictation/issues)
2. Search for similar problems
3. Create new issue with:
   - Error messages
   - Steps to reproduce
   - System information (Python version, Windows version)
   - Debug logs

## Reporting Bugs

When reporting bugs, include:
- **Python version:** `python --version`
- **OS version:** Windows 10/11
- **Error message:** Full stack trace
- **Steps to reproduce:** Detailed steps
- **Expected behavior:** What should happen
- **Actual behavior:** What actually happens
