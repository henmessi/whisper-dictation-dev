"""
Whisper Engine Module
Handles speech-to-text transcription using OpenAI's Whisper API
"""
from pathlib import Path
from typing import Optional
import os
import sys
from openai import OpenAI
import config
import config_manager  # Load user settings

# Fix encoding for Hebrew text on Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass


class WhisperEngine:
    """Transcribes audio using OpenAI Whisper API"""

    def __init__(self, model_size: Optional[str] = None):
        """
        Initialize Whisper engine

        Args:
            model_size: Model name (whisper-1 is the only available model)
        """
        self.model_name = "whisper-1"  # OpenAI's Whisper API model
        self.language = config.WHISPER_LANGUAGE
        self.model_loaded = True  # API is always "loaded"

        # Initialize OpenAI client
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("WARNING: OPENAI_API_KEY not set. Please set it as environment variable.")
            print("You can get an API key from: https://platform.openai.com/api-keys")
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)

        print(f"WhisperEngine initialized (using OpenAI API)")

    def load_model(self) -> bool:
        """
        Check if API client is ready
        Returns True if successful, False otherwise
        """
        if not self.client:
            print("OpenAI API client not initialized. Please set OPENAI_API_KEY.")
            return False

        print("OpenAI Whisper API ready")
        return True

    def transcribe(self, audio_file: str, language: Optional[str] = None) -> Optional[str]:
        """
        Transcribe audio file to text using OpenAI API

        Args:
            audio_file: Path to the audio file
            language: Language code (e.g., 'en', 'he'). If None, auto-detect

        Returns:
            Transcribed text, or None if failed
        """
        # Check if client is initialized
        if not self.client:
            print("OpenAI API client not initialized")
            return None

        # Check if file exists
        if not Path(audio_file).exists():
            print(f"Audio file not found: {audio_file}")
            return None

        try:
            import time
            start_time = time.time()

            # Show original file size
            original_size = Path(audio_file).stat().st_size / 1024  # KB
            print(f"📊 Original file: {original_size:.1f} KB")

            # Convert WAV to MP3 for faster upload (88% reduction!)
            mp3_file = None
            file_to_send = audio_file

            if config.USE_MP3_COMPRESSION:
                try:
                    from pydub import AudioSegment
                    print(f"🔄 Converting to MP3...")

                    # Load WAV and export as MP3
                    audio_segment = AudioSegment.from_wav(audio_file)
                    mp3_file = audio_file.replace('.wav', '_compressed.mp3')
                    audio_segment.export(mp3_file, format="mp3", bitrate=config.MP3_BITRATE)

                    compressed_size = Path(mp3_file).stat().st_size / 1024
                    reduction = ((original_size - compressed_size) / original_size) * 100
                    print(f"✅ MP3: {compressed_size:.1f} KB (↓{reduction:.0f}% smaller!)")

                    file_to_send = mp3_file
                except ImportError:
                    print(f"⚠️ pydub not installed - using WAV")
                    file_to_send = audio_file
                except Exception as e:
                    print(f"⚠️ MP3 conversion failed: {e} - using WAV")
                    file_to_send = audio_file

            # Use specified language or default from config
            lang = language or self.language

            # Build custom vocabulary prompt
            # NOTE: Disabled - English vocabulary prompts interfere with Hebrew transcription
            vocab_prompt = None
            # if config.ENABLE_CUSTOM_VOCABULARY and config.CUSTOM_VOCABULARY:
            #     vocab_list = config.CUSTOM_VOCABULARY[:100]
            #     vocab_prompt = ", ".join(vocab_list)
            #     print(f"📚 Using {len(vocab_list)} vocabulary hints")

            # Open audio file and send to API
            print(f"📤 Sending to OpenAI...")
            with open(file_to_send, "rb") as audio:
                kwargs = {
                    "model": self.model_name,
                    "file": audio,
                    "response_format": "text",
                }

                # Add language if specified
                if lang:
                    kwargs["language"] = lang

                # Add vocabulary prompt if enabled
                if vocab_prompt:
                    kwargs["prompt"] = vocab_prompt

                # Call API
                transcript = self.client.audio.transcriptions.create(**kwargs)

            # Clean up MP3 if created
            if mp3_file and Path(mp3_file).exists():
                try:
                    Path(mp3_file).unlink()
                except:
                    pass

            # Extract text
            if isinstance(transcript, str):
                text = transcript.strip()
            else:
                text = transcript.text.strip()

            # Clean up Unicode control characters (RTL markers, etc.)
            import re
            # Remove RTL/LTR embedding and override characters
            text = re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069]', '', text)
            text = ' '.join(text.split())  # Normalize whitespace

            elapsed = time.time() - start_time
            print(f"⏱️ Total: {elapsed:.2f}s | Text: {len(text)} chars")

            if config.DEBUG_MODE:
                print(f"Raw transcription: {text}")

            # Apply post-processing
            if config.ENABLE_POST_PROCESSING:
                text = config.post_process_text(text)
                if config.DEBUG_MODE:
                    print(f"Post-processed: {text}")

            return text

        except Exception as e:
            print(f"Error during transcription: {e}")
            return None

    def transcribe_with_timestamps(self, audio_file: str) -> Optional[dict]:
        """
        Transcribe with timestamps using verbose JSON format

        Returns dict with segments and timestamps
        """
        if not self.client:
            return None

        try:
            with open(audio_file, "rb") as audio:
                transcript = self.client.audio.transcriptions.create(
                    model=self.model_name,
                    file=audio,
                    response_format="verbose_json",
                    language=self.language
                )
            return transcript.model_dump()
        except Exception as e:
            print(f"Error during transcription with timestamps: {e}")
            return None

    def unload_model(self):
        """No-op for API version"""
        print("Using API - no model to unload")

    def get_available_models(self) -> list:
        """Get list of available Whisper models"""
        return ["whisper-1"]

    def get_model_info(self) -> dict:
        """Get information about current model"""
        return {
            "model_name": self.model_name,
            "mode": "api",
            "language": self.language,
            "loaded": self.model_loaded,
            "api_key_set": self.client is not None
        }


# Test function
if __name__ == "__main__":
    print("Testing Whisper Engine...")

    engine = WhisperEngine()
    print(f"Model info: {engine.get_model_info()}")

    # Test with a sample audio file (you need to provide one)
    test_file = "test_audio.wav"
    if Path(test_file).exists():
        text = engine.transcribe(test_file)
        print(f"Transcribed text: {text}")
    else:
        print(f"Test file not found: {test_file}")
        print("Create an audio file to test transcription")
