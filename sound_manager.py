"""
Sound Manager for Whisper Dictation
Handles all sound alerts and notifications with volume control
"""
import winsound
import threading
import config

class SoundManager:
    """Manages sound alerts for different events"""

    def __init__(self):
        self.enabled = getattr(config, 'ENABLE_SOUND_ALERTS', True)
        self.volume = getattr(config, 'SOUND_VOLUME', 5)  # 1-10

    def _adjust_frequency(self, base_freq):
        """Adjust frequency based on volume (higher volume = slightly higher pitch)"""
        # Volume multiplier: 1-10 → 0.8-1.2
        multiplier = 0.8 + (self.volume / 25.0)
        return int(base_freq * multiplier)

    def _adjust_duration(self, base_duration):
        """Adjust duration based on volume (higher volume = slightly longer)"""
        # Volume multiplier: 1-10 → 0.7-1.3
        multiplier = 0.7 + (self.volume / 16.67)
        return int(base_duration * multiplier)

    def play_recording_start(self):
        """Play sound when recording starts"""
        if not self.enabled or not getattr(config, 'SOUND_RECORDING_START', True):
            return

        def play():
            try:
                freq = self._adjust_frequency(800)
                duration = self._adjust_duration(100)
                winsound.Beep(freq, duration)
            except Exception as e:
                print(f"Sound failed: {e}")

        threading.Thread(target=play, daemon=True).start()

    def play_recording_stop(self):
        """Play sound when recording stops"""
        if not self.enabled or not getattr(config, 'SOUND_RECORDING_STOP', True):
            return

        def play():
            try:
                freq = self._adjust_frequency(600)
                duration = self._adjust_duration(100)
                winsound.Beep(freq, duration)
            except Exception as e:
                print(f"Sound failed: {e}")

        threading.Thread(target=play, daemon=True).start()

    def play_transcription_ready(self):
        """Play sound when transcription is ready (MOST IMPORTANT!)"""
        if not self.enabled or not getattr(config, 'SOUND_TRANSCRIPTION_READY', True):
            return

        def play():
            try:
                # Two cheerful beeps - ding ding!
                freq1 = self._adjust_frequency(600)
                freq2 = self._adjust_frequency(800)
                duration = self._adjust_duration(150)

                winsound.Beep(freq1, duration)
                winsound.Beep(freq2, duration)
            except Exception as e:
                print(f"Sound failed: {e}")

        threading.Thread(target=play, daemon=True).start()

    def play_error(self):
        """Play sound when error occurs"""
        if not self.enabled:
            return

        def play():
            try:
                # Low error beep
                winsound.Beep(400, 300)
            except Exception as e:
                print(f"Sound failed: {e}")

        threading.Thread(target=play, daemon=True).start()
