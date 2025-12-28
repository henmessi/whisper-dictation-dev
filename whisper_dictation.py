"""
Whisper Dictation - Clean Final Version
- Records voice
- Transcribes to text
- Automatically injects where cursor is
- Saves to SQLite database
"""
import sys
import os

# API Key - Set via environment variable OPENAI_API_KEY
# Run: setx OPENAI_API_KEY "your-key-here" in Command Prompt

# Fix encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from PyQt6.QtWidgets import QApplication, QPushButton, QWidget, QMenu, QSystemTrayIcon
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QPoint
from PyQt6.QtGui import QFont, QAction, QIcon, QCursor
import pyperclip
import pyautogui  # More reliable than pynput for auto-paste
import time
import subprocess

from audio_recorder import AudioRecorder
from whisper_engine import WhisperEngine
from history_db import HistoryDB
from autostart import AutoStartManager
from sound_manager import SoundManager
from history_viewer import HistoryViewer
import config_manager  # Load user settings
import argparse

class TranscriptionThread(QThread):
    finished = pyqtSignal(str, str)
    error = pyqtSignal(str)

    def __init__(self, audio_file):
        super().__init__()
        self.audio_file = audio_file
        self.engine = WhisperEngine()

    def run(self):
        try:
            text = self.engine.transcribe(self.audio_file, language="he")
            if text:
                self.finished.emit(text, self.audio_file)
            else:
                self.error.emit("No text")
        except Exception as e:
            self.error.emit(str(e))

class MicButton(QWidget):
    def __init__(self, db: HistoryDB):
        super().__init__()
        self.recording = False
        self.recorder = AudioRecorder()
        self.db = db
        self.thread = None

        # Sound manager for audio feedback
        self.sound_manager = SoundManager()

        # For draggable button
        self.dragging = False
        self.drag_position = None
        self.offset = None
        self.press_time = None

        # Performance tracking
        self.recording_start_time = None
        self.recording_stop_time = None
        self.transcription_start_time = None
        self.transcription_end_time = None

        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.btn = QPushButton("🎙️", self)
        self.btn.setFixedSize(80, 80)
        self.btn.setFont(QFont("Arial", 32))
        self.btn.clicked.connect(self.toggle_recording)
        self.btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Install event filter to catch mouse events on button
        self.btn.installEventFilter(self)

        self.apply_idle_style()

        self.setFixedSize(80, 80)

        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - 80) // 2
        y = screen.height() - 150
        self.move(x, y)

        # Create system tray icon
        self.create_tray_icon()

    def create_tray_icon(self):
        """Create system tray icon"""
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip("Whisper Dictation - Click to show button")

        # Create icon from file
        from PyQt6.QtGui import QPixmap, QIcon
        from pathlib import Path
        icon_path = Path(__file__).parent / "assets" / "app.ico"
        if icon_path.exists():
            icon = QIcon(str(icon_path))
        else:
            # Fallback to standard icon
            icon = self.style().standardIcon(self.style().StandardPixmap.SP_MediaVolume)
        self.tray.setIcon(icon)

        # Also set window icon
        self.setWindowIcon(icon)

        # Context menu for tray
        tray_menu = QMenu()

        # Double-click to show button
        self.tray.activated.connect(self.on_tray_activated)

        show_action = QAction("🎙️ Show Recording Button", self)
        show_action.triggered.connect(self.show_button)
        tray_menu.addAction(show_action)

        history_action = QAction("📝 View History", self)
        history_action.triggered.connect(self.show_history)
        tray_menu.addAction(history_action)

        tray_menu.addSeparator()

        # Auto-start toggle
        self.autostart_manager = AutoStartManager("WhisperDictation")
        self.autostart_action = QAction("🚀 Start with Windows", self)
        self.autostart_action.setCheckable(True)
        self.autostart_action.setChecked(self.autostart_manager.is_enabled())
        self.autostart_action.triggered.connect(self.toggle_autostart)
        tray_menu.addAction(self.autostart_action)

        tray_menu.addSeparator()

        quit_action = QAction("❌ Exit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        tray_menu.addAction(quit_action)

        self.tray.setContextMenu(tray_menu)
        self.tray.show()

    def on_tray_activated(self, reason):
        """Handle tray icon clicks"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_button()
        elif reason == QSystemTrayIcon.ActivationReason.Trigger:
            # Single click - show menu
            pass

    def show_button(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def show_context_menu(self, position):
        menu = QMenu()

        history_action = QAction("📝 View History", self)
        history_action.triggered.connect(self.show_history)
        menu.addAction(history_action)

        menu.addSeparator()

        quit_action = QAction("❌ Exit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        menu.exec(self.mapToGlobal(position))

    def show_history(self):
        """Open history viewer as a window"""
        try:
            # Keep reference to prevent garbage collection
            if not hasattr(self, 'history_window') or self.history_window is None:
                self.history_window = HistoryViewer()
            self.history_window.show()
            self.history_window.raise_()
            self.history_window.activateWindow()
        except Exception as e:
            print(f"Error opening history: {e}")

    def toggle_autostart(self):
        """Toggle auto-start on Windows boot"""
        if self.autostart_action.isChecked():
            # Enable auto-start
            if self.autostart_manager.enable():
                print("✅ Auto-start enabled")
                self.tray.showMessage(
                    "Whisper Dictation",
                    "Auto-start enabled! App will launch on Windows startup.",
                    QSystemTrayIcon.MessageIcon.Information,
                    3000
                )
            else:
                print("❌ Failed to enable auto-start")
                self.autostart_action.setChecked(False)
                self.tray.showMessage(
                    "Whisper Dictation",
                    "Failed to enable auto-start. Check permissions.",
                    QSystemTrayIcon.MessageIcon.Warning,
                    3000
                )
        else:
            # Disable auto-start
            if self.autostart_manager.disable():
                print("✅ Auto-start disabled")
                self.tray.showMessage(
                    "Whisper Dictation",
                    "Auto-start disabled. App won't launch automatically.",
                    QSystemTrayIcon.MessageIcon.Information,
                    3000
                )
            else:
                print("❌ Failed to disable auto-start")
                self.autostart_action.setChecked(True)
                self.tray.showMessage(
                    "Whisper Dictation",
                    "Failed to disable auto-start. Check permissions.",
                    QSystemTrayIcon.MessageIcon.Warning,
                    3000
                )

    def apply_idle_style(self):
        # DEV version: GREEN button to distinguish from stable (black)
        self.btn.setStyleSheet("""
            QPushButton {
                background-color: #1a5c1a;
                color: white;
                border-radius: 40px;
                border: 4px solid #2d8c2d;
                outline: none;
            }
            QPushButton:hover { background-color: #228b22; }
            QPushButton:focus { outline: none; }
        """)

    def apply_recording_style(self):
        self.btn.setStyleSheet("""
            QPushButton {
                background-color: #ff4444;
                color: white;
                border-radius: 40px;
                border: 4px solid #ff0000;
                outline: none;
            }
            QPushButton:focus { outline: none; }
        """)

    def toggle_recording(self):
        if self.recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        print("\n🔴 RECORDING!")
        self.recording = True
        self.recording_start_time = time.time()
        self.apply_recording_style()
        self.recorder.start()

        # Play start sound
        self.sound_manager.play_recording_start()

    def stop_recording(self):
        print("⏹️  STOPPING...")
        self.recording = False
        self.recording_stop_time = time.time()
        self.apply_idle_style()

        # Play stop sound
        self.sound_manager.play_recording_stop()

        # Calculate recording duration
        recording_duration = self.recording_stop_time - self.recording_start_time
        print(f"⏱️  Recording duration: {recording_duration:.2f}s")

        audio_file = self.recorder.stop()
        if not audio_file:
            return

        print(f"✅ Saved: {audio_file}")

        # Start timer for transcription
        self.transcription_start_time = time.time()

        self.thread = TranscriptionThread(audio_file)
        self.thread.finished.connect(self.on_transcribed)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_transcribed(self, text, audio_file):
        # Stop transcription timer
        self.transcription_end_time = time.time()
        transcription_time = self.transcription_end_time - self.transcription_start_time
        total_time = self.transcription_end_time - self.recording_stop_time

        print(f"\n✅ TEXT: {text}")
        print(f"\n⏱️  PERFORMANCE METRICS:")
        print(f"   📊 Transcription time: {transcription_time:.2f}s")
        print(f"   📊 Total wait time: {total_time:.2f}s")

        # Save to database
        self.db.add_entry(audio_file, text, language="he")

        # Play ready sound (MOST IMPORTANT!)
        self.sound_manager.play_transcription_ready()

        # Visual feedback first
        self.btn.setText("✅")
        QApplication.processEvents()

        # Copy to clipboard
        print("\n📋 COPYING TO CLIPBOARD...")
        pyperclip.copy(text)
        time.sleep(0.05)  # Minimal delay

        # Verify clipboard
        clipboard_content = pyperclip.paste()
        if clipboard_content != text:
            print(f"⚠️ Clipboard verification failed!")
            print(f"Expected: {text}")
            print(f"Got: {clipboard_content}")

        # Auto-paste with PyAutoGUI - try multiple methods
        paste_success = False
        try:
            print("🔄 Method 1: Attempting auto-paste with hotkey...")

            # Method 1: Standard hotkey
            pyautogui.hotkey('ctrl', 'v', interval=0.05)
            time.sleep(0.05)
            paste_success = True
            print(f"✅ TEXT PASTED AUTOMATICALLY!")

        except Exception as e:
            print(f"⚠️ Method 1 failed: {e}")

            # Method 2: Individual key presses
            try:
                print("🔄 Method 2: Trying individual keys...")
                pyautogui.keyDown('ctrl')
                time.sleep(0.02)
                pyautogui.press('v')
                time.sleep(0.02)
                pyautogui.keyUp('ctrl')
                time.sleep(0.02)
                paste_success = True
                print(f"✅ TEXT PASTED (Method 2)!")
            except Exception as e2:
                print(f"⚠️ Method 2 failed: {e2}")
                print("📋 Text is in clipboard - press Ctrl+V manually")

        # Restore button faster
        QTimer.singleShot(800, lambda: self.btn.setText("🎙️"))

    def on_error(self, error):
        print(f"❌ ERROR: {error}")
        self.btn.setText("❌")
        QApplication.processEvents()
        QTimer.singleShot(1000, lambda: self.btn.setText("🎙️"))

    # === Draggable Button Functionality ===

    def eventFilter(self, obj, event):
        """Filter events from the button to enable dragging"""
        if obj == self.btn:
            from PyQt6.QtCore import QEvent

            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    self.drag_position = event.globalPosition().toPoint()
                    self.offset = self.pos()
                    self.dragging = False
                    # Let the event pass through for now
                    return False

            elif event.type() == QEvent.Type.MouseMove:
                if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
                    delta = event.globalPosition().toPoint() - self.drag_position
                    # If moved more than 5 pixels, start dragging
                    if not self.dragging and (abs(delta.x()) > 5 or abs(delta.y()) > 5):
                        self.dragging = True

                    if self.dragging:
                        self.move(self.offset + delta)
                        return True  # Block the event from reaching the button

            elif event.type() == QEvent.Type.MouseButtonRelease:
                if event.button() == Qt.MouseButton.LeftButton:
                    was_dragging = self.dragging
                    self.drag_position = None
                    self.offset = None
                    self.dragging = False

                    # If we were dragging, block the click event
                    if was_dragging:
                        return True

        return super().eventFilter(obj, event)


def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Whisper Dictation - Voice-to-Text Transcription")
    parser.add_argument("--enable-autostart", action="store_true", help="Enable auto-start on Windows boot")
    parser.add_argument("--disable-autostart", action="store_true", help="Disable auto-start")
    parser.add_argument("--check-autostart", action="store_true", help="Check auto-start status")
    args = parser.parse_args()

    # Handle auto-start commands (non-GUI operations)
    autostart_manager = AutoStartManager("WhisperDictation")

    if args.enable_autostart:
        if autostart_manager.enable():
            print("✅ Auto-start enabled successfully!")
        else:
            print("❌ Failed to enable auto-start")
        sys.exit(0)

    if args.disable_autostart:
        if autostart_manager.disable():
            print("✅ Auto-start disabled successfully!")
        else:
            print("❌ Failed to disable auto-start")
        sys.exit(0)

    if args.check_autostart:
        if autostart_manager.is_enabled():
            print(f"✅ Auto-start is enabled: {autostart_manager.get_path()}")
        else:
            print("❌ Auto-start is not enabled")
        sys.exit(0)

    # Start GUI application
    print("=" * 70)
    print("  🎤 Whisper Dictation")
    print("=" * 70)

    app = QApplication(sys.argv)
    app.setApplicationName("Whisper Dictation")
    app.setQuitOnLastWindowClosed(False)

    db = HistoryDB()
    print(f"Database: {db.get_count()} entries")

    # Create button - it will create its own tray icon
    button = MicButton(db)
    button.show()

    # Keep a reference to prevent garbage collection
    app.button = button

    print("\n✅ Ready! Click button to record, right-click for history")
    print("💡 Tray icon (🔊) will stay even if button is closed")
    print("=" * 70)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
