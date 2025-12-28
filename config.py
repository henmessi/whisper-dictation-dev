"""
Configuration file for Whisper Dictation App
"""
import os
from pathlib import Path

# Application Settings
APP_NAME = "Whisper Dictation DEV"
APP_VERSION = "1.0.0-dev"

# Whisper Model Settings
WHISPER_MODEL_SIZE = "base"  # Options: tiny, base, small, medium, large, turbo
WHISPER_DEVICE = "cpu"  # Options: cpu, cuda
WHISPER_LANGUAGE = "he"  # Hebrew by default! Options: "he" (Hebrew), "en" (English), None (auto-detect)

# Audio Recording Settings
SAMPLE_RATE = 16000  # Hz - Whisper works best with 16kHz
CHANNELS = 1  # Mono audio
CHUNK_SIZE = 1024  # Audio buffer size
AUDIO_FORMAT = "wav"

# UI Settings
BUTTON_SIZE = 60  # pixels
BUTTON_POSITION_X = "center"  # or number in pixels
BUTTON_POSITION_Y = 100  # pixels from bottom
# DEV version uses GREEN button to distinguish from stable (black)
BUTTON_COLOR_IDLE = "#1a5c1a"  # Dark green for DEV
BUTTON_COLOR_RECORDING = "#ff4444"
BUTTON_BORDER_COLOR_IDLE = "#2d8c2d"  # Green border for DEV
BUTTON_BORDER_COLOR_RECORDING = "#ff0000"

# Hotkey Settings
HOTKEY_TOGGLE = "ctrl+win"  # Hotkey to start/stop recording
ENABLE_HOTKEY = True

# Text Injection Settings
INJECTION_METHOD = "clipboard"  # Options: clipboard, keyboard
INJECTION_DELAY = 0.1  # seconds - delay before/after injection

# Personal Dictionary - Custom replacements
PERSONAL_DICTIONARY = {
    "kithub": "KitHub",
    "jarvis": "JARVIS",
    "hen": "Hen Messika",
    "gitlab": "GitLab",
    "kubernetes": "Kubernetes",
    "kubectl": "kubectl",
    # Add your custom terms here
}

# Text Snippets - Voice shortcuts
SNIPPETS = {
    "my email": "hen@kithub.cloud",
    "my phone": "+972-XX-XXX-XXXX",
    # Add your custom snippets here
}

# System Settings
AUTO_START = False  # Start with Windows
MINIMIZE_TO_TRAY = True
SHOW_NOTIFICATIONS = True

# Paths
import sys
import os

def get_app_base_dir():
    """Get base directory (works with PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable - use AppData (separate folder for DEV!)
        return Path(os.path.expanduser("~")) / "AppData" / "Local" / "WhisperDictationDev"
    else:
        # Running as script
        return Path(__file__).parent

BASE_DIR = get_app_base_dir()
TEMP_DIR = BASE_DIR / "temp"
LOGS_DIR = BASE_DIR / "logs"
MODELS_DIR = BASE_DIR / "models"

# Create directories if they don't exist
BASE_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Advanced Settings
DEBUG_MODE = True  # Enable debug mode to see what's happening!
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR
SAVE_AUDIO_FILES = True  # Keep audio files for debugging - SO WE CAN CHECK THEM!
MAX_RECORDING_TIME = 300  # seconds (5 minutes)

# AI Enhancement Settings
ENABLE_GPT4_PUNCTUATION = False  # DISABLED FOR TESTING - Use GPT-4o-mini to improve punctuation (costs ~$0.0001 per transcription)

# Sound Alert Settings
ENABLE_SOUND_ALERTS = True
SOUND_RECORDING_START = True
SOUND_RECORDING_STOP = True
SOUND_TRANSCRIPTION_READY = True
SOUND_VOLUME = 5  # 1-10 scale

# Audio Compression (MP3) - Reduces file size by 88%!
# DISABLED: Was causing audio corruption/duplicated text
USE_MP3_COMPRESSION = False
MP3_BITRATE = "64k"  # Good quality for voice

# Custom Vocabulary - Help Whisper recognize specific words
ENABLE_CUSTOM_VOCABULARY = True
CUSTOM_VOCABULARY = [
    "KitHub",
    "JARVIS",
    "Python",
    "JavaScript",
    "TypeScript",
    "React",
    "Vue",
    "Angular",
    "API",
    "REST",
    "JSON",
    "GitHub",
    "GitLab",
    "Docker"
]

# Post-Processing Settings
ENABLE_POST_PROCESSING = False  # Apply text replacements from PERSONAL_DICTIONARY

def post_process_text(text: str) -> str:
    """Apply personal dictionary replacements to transcribed text"""
    if not ENABLE_POST_PROCESSING:
        return text

    result = text
    for old_word, new_word in PERSONAL_DICTIONARY.items():
        # Case-insensitive replacement
        import re
        result = re.sub(rf'\b{re.escape(old_word)}\b', new_word, result, flags=re.IGNORECASE)

    return result
