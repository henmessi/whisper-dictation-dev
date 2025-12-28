"""
Fixed Audio Recording Module - Records in REAL TIME!
"""
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

import sounddevice as sd
import numpy as np
import wave
import tempfile
import time
from pathlib import Path
from typing import Optional
import config
import threading


class AudioRecorder:
    """Records audio from the microphone in REAL TIME using sounddevice"""

    def __init__(self):
        self.rate = config.SAMPLE_RATE
        self.channels = config.CHANNELS
        self.recording = False
        self.audio_chunks = []
        self.stream = None
        self.start_time = None

    def _audio_callback(self, indata, frames, time_info, status):
        """Callback function for sounddevice - called for each audio chunk"""
        if status:
            print(f"Audio status: {status}")

        if self.recording:
            # Copy the audio data
            self.audio_chunks.append(indata.copy())

    def start(self) -> bool:
        """
        Start recording audio from the microphone IN REAL TIME
        Returns True if recording started successfully, False otherwise
        """
        if self.recording:
            print("Already recording")
            return False

        try:
            # Clear previous recording
            self.audio_chunks = []
            self.recording = True
            self.start_time = time.time()

            # Start the input stream
            self.stream = sd.InputStream(
                samplerate=self.rate,
                channels=self.channels,
                dtype='int16',
                callback=self._audio_callback
            )
            self.stream.start()

            print(f"✓ Recording STARTED at {self.rate}Hz - recording in REAL TIME!")
            return True

        except Exception as e:
            print(f"✗ Error starting recording: {e}")
            self.recording = False
            return False

    def stop(self) -> Optional[str]:
        """
        Stop recording and save audio to a temporary file
        Returns the path to the saved audio file, or None if failed
        """
        if not self.recording:
            print("Not currently recording")
            return None

        try:
            # Stop recording
            self.recording = False

            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None

            duration = time.time() - self.start_time
            print(f"✓ Recording STOPPED. Duration: {duration:.2f}s")

            # Check if we have any audio data
            if not self.audio_chunks:
                print("✗ No audio data recorded")
                return None

            # Concatenate all chunks
            audio_data = np.concatenate(self.audio_chunks, axis=0)

            print(f"✓ Recorded {len(self.audio_chunks)} chunks, total {len(audio_data)} frames")

            # Create temporary file path
            if config.SAVE_AUDIO_FILES:
                timestamp = time.strftime("%Y%m%d-%H%M%S")
                temp_file = str(config.TEMP_DIR / f"recording_{timestamp}.wav")
            else:
                temp_file = tempfile.mktemp(suffix=".wav", dir=config.TEMP_DIR)

            # Write WAV file
            wf = wave.open(temp_file, 'wb')
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)  # 16-bit audio
            wf.setframerate(self.rate)
            wf.writeframes(audio_data.tobytes())
            wf.close()

            file_size = Path(temp_file).stat().st_size
            print(f"✓ Audio saved to: {temp_file}")
            print(f"  File size: {file_size} bytes ({file_size/1024:.1f} KB)")

            return temp_file

        except Exception as e:
            print(f"✗ Error saving audio file: {e}")
            import traceback
            traceback.print_exc()
            return None

    def is_recording(self) -> bool:
        """Check if currently recording"""
        return self.recording

    def get_recording_duration(self) -> float:
        """Get current recording duration in seconds"""
        if self.recording and self.start_time:
            return time.time() - self.start_time
        return 0.0


# Test the recorder
if __name__ == "__main__":
    print("=" * 60)
    print("  AUDIO RECORDER TEST")
    print("=" * 60)
    print()

    recorder = AudioRecorder()

    print("Starting recording in 2 seconds...")
    print("Say something for 5 seconds!")
    time.sleep(2)

    recorder.start()

    # Record for 5 seconds
    for i in range(5, 0, -1):
        print(f"Recording... {i} seconds left")
        time.sleep(1)

    print()
    audio_file = recorder.stop()

    if audio_file:
        print()
        print("=" * 60)
        print("  SUCCESS!")
        print(f"  Audio file: {audio_file}")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("  FAILED!")
        print("=" * 60)
