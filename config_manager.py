"""
Configuration Manager for Whisper Dictation
Manages user settings in a JSON file
"""
import json
from pathlib import Path
import config

CONFIG_FILE = Path("user_settings.json")

DEFAULT_SETTINGS = {
    "sound": {
        "enabled": True,
        "recording_start": True,
        "recording_stop": True,
        "transcription_ready": True,
        "volume": 5
    },
    "vocabulary": {
        "enabled": True,
        "words": [
            "KitHub", "JARVIS",
            "Python", "JavaScript", "TypeScript", "React", "Vue", "Angular",
            "API", "REST", "JSON", "GitHub", "GitLab", "Docker"
        ]
    },
    "performance": {
        "mp3_compression": True,
        "show_timer": True
    }
}


def load_settings():
    """Load settings from JSON file"""
    if not CONFIG_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS

    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
        return settings
    except Exception as e:
        print(f"Error loading settings: {e}")
        return DEFAULT_SETTINGS


def save_settings(settings):
    """Save settings to JSON file"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving settings: {e}")
        return False


def get_sound_enabled():
    """Get sound enabled setting"""
    settings = load_settings()
    return settings.get("sound", {}).get("enabled", True)


def get_sound_volume():
    """Get sound volume setting"""
    settings = load_settings()
    return settings.get("sound", {}).get("volume", 5)


def get_custom_vocabulary():
    """Get custom vocabulary"""
    settings = load_settings()
    return settings.get("vocabulary", {}).get("words", [])


def get_vocabulary_enabled():
    """Get vocabulary enabled setting"""
    settings = load_settings()
    return settings.get("vocabulary", {}).get("enabled", True)


def get_mp3_enabled():
    """Get MP3 compression enabled setting"""
    settings = load_settings()
    return settings.get("performance", {}).get("mp3_compression", True)


# Apply settings on import
_settings = load_settings()

# Override config with user settings
config.ENABLE_SOUND_ALERTS = _settings.get("sound", {}).get("enabled", True)
config.SOUND_RECORDING_START = _settings.get("sound", {}).get("recording_start", True)
config.SOUND_RECORDING_STOP = _settings.get("sound", {}).get("recording_stop", True)
config.SOUND_TRANSCRIPTION_READY = _settings.get("sound", {}).get("transcription_ready", True)
config.SOUND_VOLUME = _settings.get("sound", {}).get("volume", 5)

config.ENABLE_CUSTOM_VOCABULARY = _settings.get("vocabulary", {}).get("enabled", True)
config.CUSTOM_VOCABULARY = _settings.get("vocabulary", {}).get("words", [])

config.USE_MP3_COMPRESSION = _settings.get("performance", {}).get("mp3_compression", True)
