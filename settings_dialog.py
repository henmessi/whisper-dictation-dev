"""
Settings Dialog for Whisper Dictation
Allows users to configure sound alerts, vocabulary, and other options
"""
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QCheckBox, QSlider, QPushButton, QTextEdit,
                             QGroupBox, QTabWidget, QWidget, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import config

class SettingsDialog(QDialog):
    """Settings dialog for app configuration"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ הגדרות - Whisper Dictation")
        self.setGeometry(200, 200, 700, 600)
        self.init_ui()
        self.load_current_settings()

    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("⚙️ הגדרות")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Tabs
        tabs = QTabWidget()

        # Tab 1: Sound Settings
        sound_tab = self.create_sound_tab()
        tabs.addTab(sound_tab, "🔊 צלילים")

        # Tab 2: Vocabulary Settings
        vocab_tab = self.create_vocabulary_tab()
        tabs.addTab(vocab_tab, "📚 מילון")

        # Tab 3: Performance Settings
        perf_tab = self.create_performance_tab()
        tabs.addTab(perf_tab, "⚡ ביצועים")

        layout.addWidget(tabs)

        # Buttons
        buttons_layout = QHBoxLayout()

        save_btn = QPushButton("💾 שמור")
        save_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        save_btn.clicked.connect(self.save_settings)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)

        cancel_btn = QPushButton("❌ ביטול")
        cancel_btn.setFont(QFont("Arial", 12))
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)

        test_sound_btn = QPushButton("🔔 בדוק צליל")
        test_sound_btn.setFont(QFont("Arial", 12))
        test_sound_btn.clicked.connect(self.test_sound)
        test_sound_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)

        buttons_layout.addWidget(test_sound_btn)
        buttons_layout.addStretch()
        buttons_layout.addWidget(cancel_btn)
        buttons_layout.addWidget(save_btn)

        layout.addLayout(buttons_layout)

    def create_sound_tab(self):
        """Create sound settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Enable/Disable sounds
        sound_group = QGroupBox("🔊 צלילי התראה")
        sound_group.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        sound_layout = QVBoxLayout()

        self.enable_sounds_cb = QCheckBox("הפעל צלילי התראה")
        self.enable_sounds_cb.setFont(QFont("Arial", 10))
        self.enable_sounds_cb.toggled.connect(self.toggle_sound_options)
        sound_layout.addWidget(self.enable_sounds_cb)

        # Individual sound toggles
        self.sound_start_cb = QCheckBox("🔴 צליל התחלת הקלטה")
        self.sound_start_cb.setFont(QFont("Arial", 10))
        sound_layout.addWidget(self.sound_start_cb)

        self.sound_stop_cb = QCheckBox("⏹️ צליל עצירת הקלטה")
        self.sound_stop_cb.setFont(QFont("Arial", 10))
        sound_layout.addWidget(self.sound_stop_cb)

        self.sound_ready_cb = QCheckBox("✅ צליל תמלול מוכן (הכי חשוב!)")
        self.sound_ready_cb.setFont(QFont("Arial", 10))
        sound_layout.addWidget(self.sound_ready_cb)

        sound_group.setLayout(sound_layout)
        layout.addWidget(sound_group)

        # Volume control
        volume_group = QGroupBox("🔉 עוצמת קול")
        volume_group.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        volume_layout = QVBoxLayout()

        volume_info = QLabel("התאם את עוצמת הצלילים (1-10):")
        volume_info.setFont(QFont("Arial", 9))
        volume_layout.addWidget(volume_info)

        volume_slider_layout = QHBoxLayout()

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(1)
        self.volume_slider.setMaximum(10)
        self.volume_slider.setValue(5)
        self.volume_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.volume_slider.setTickInterval(1)
        self.volume_slider.valueChanged.connect(self.update_volume_label)

        self.volume_label = QLabel("5")
        self.volume_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.volume_label.setFixedWidth(30)

        volume_slider_layout.addWidget(QLabel("🔉"))
        volume_slider_layout.addWidget(self.volume_slider)
        volume_slider_layout.addWidget(self.volume_label)
        volume_slider_layout.addWidget(QLabel("🔊"))

        volume_layout.addLayout(volume_slider_layout)

        volume_note = QLabel("💡 טיפ: עוצמה 1-3 = שקט, 4-7 = בינוני, 8-10 = חזק")
        volume_note.setFont(QFont("Arial", 8))
        volume_note.setStyleSheet("color: #666;")
        volume_layout.addWidget(volume_note)

        volume_group.setLayout(volume_layout)
        layout.addWidget(volume_group)

        layout.addStretch()

        return tab

    def create_vocabulary_tab(self):
        """Create vocabulary settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        vocab_group = QGroupBox("📚 מילון מותאם אישית")
        vocab_group.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        vocab_layout = QVBoxLayout()

        self.enable_vocab_cb = QCheckBox("הפעל מילון מותאם אישית")
        self.enable_vocab_cb.setFont(QFont("Arial", 10))
        vocab_layout.addWidget(self.enable_vocab_cb)

        info_label = QLabel(
            "הוסף מילים/מונחים שאתה משתמש בהם הרבה.\n"
            "כל מילה בשורה נפרדת.\n"
            "דוגמאות: KitHub, JARVIS, Python, React, וכו'"
        )
        info_label.setFont(QFont("Arial", 9))
        info_label.setStyleSheet("color: #666; margin: 10px 0;")
        vocab_layout.addWidget(info_label)

        self.vocab_text = QTextEdit()
        self.vocab_text.setFont(QFont("Consolas", 10))
        self.vocab_text.setPlaceholderText(
            "KitHub\n"
            "JARVIS\n"
            "Python\n"
            "JavaScript\n"
            "...\n"
        )
        vocab_layout.addWidget(self.vocab_text)

        vocab_group.setLayout(vocab_layout)
        layout.addWidget(vocab_group)

        return tab

    def create_performance_tab(self):
        """Create performance settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        compression_group = QGroupBox("🗜️ דחיסת קבצים")
        compression_group.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        compression_layout = QVBoxLayout()

        self.enable_mp3_cb = QCheckBox("השתמש בדחיסת MP3 (הקטנה של 88%!)")
        self.enable_mp3_cb.setFont(QFont("Arial", 10))
        compression_layout.addWidget(self.enable_mp3_cb)

        mp3_info = QLabel(
            "💡 דחיסת MP3 מקטינה את גודל הקבצים ב-88% ומאיצה העלאה.\n"
            "מומלץ לחיבור אינטרנט איטי."
        )
        mp3_info.setFont(QFont("Arial", 9))
        mp3_info.setStyleSheet("color: #666; margin: 10px 0;")
        compression_layout.addWidget(mp3_info)

        compression_group.setLayout(compression_layout)
        layout.addWidget(compression_group)

        # Timer display
        timer_group = QGroupBox("⏱️ טיימר ביצועים")
        timer_group.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        timer_layout = QVBoxLayout()

        self.show_timer_cb = QCheckBox("הצג מדדי ביצועים בקונסולה")
        self.show_timer_cb.setFont(QFont("Arial", 10))
        timer_layout.addWidget(self.show_timer_cb)

        timer_info = QLabel(
            "💡 טיימר מציג כמה זמן לוקח כל שלב:\n"
            "- זמן הקלטה\n"
            "- זמן תמלול\n"
            "- זמן המתנה כולל"
        )
        timer_info.setFont(QFont("Arial", 9))
        timer_info.setStyleSheet("color: #666; margin: 10px 0;")
        timer_layout.addWidget(timer_info)

        timer_group.setLayout(timer_layout)
        layout.addWidget(timer_group)

        layout.addStretch()

        return tab

    def load_current_settings(self):
        """Load current settings from config"""
        # Sound settings
        self.enable_sounds_cb.setChecked(getattr(config, 'ENABLE_SOUND_ALERTS', True))
        self.sound_start_cb.setChecked(getattr(config, 'SOUND_RECORDING_START', True))
        self.sound_stop_cb.setChecked(getattr(config, 'SOUND_RECORDING_STOP', True))
        self.sound_ready_cb.setChecked(getattr(config, 'SOUND_TRANSCRIPTION_READY', True))

        # Volume (default 5)
        volume = getattr(config, 'SOUND_VOLUME', 5)
        self.volume_slider.setValue(int(volume))

        # Vocabulary
        self.enable_vocab_cb.setChecked(getattr(config, 'ENABLE_CUSTOM_VOCABULARY', True))
        vocab_list = getattr(config, 'CUSTOM_VOCABULARY', [])
        self.vocab_text.setPlainText("\n".join(vocab_list))

        # Performance
        self.enable_mp3_cb.setChecked(getattr(config, 'USE_MP3_COMPRESSION', True))
        self.show_timer_cb.setChecked(True)  # Always on for now

        # Enable/disable sound options based on master toggle
        self.toggle_sound_options(self.enable_sounds_cb.isChecked())

    def toggle_sound_options(self, enabled):
        """Enable/disable sound options"""
        self.sound_start_cb.setEnabled(enabled)
        self.sound_stop_cb.setEnabled(enabled)
        self.sound_ready_cb.setEnabled(enabled)
        self.volume_slider.setEnabled(enabled)

    def update_volume_label(self, value):
        """Update volume label"""
        self.volume_label.setText(str(value))

    def test_sound(self):
        """Play test sound"""
        try:
            from sound_manager import SoundManager
            sound = SoundManager()

            # Adjust volume for test
            volume = self.volume_slider.value()

            # Play all three sounds
            if self.sound_ready_cb.isChecked():
                sound.play_transcription_ready()

        except Exception as e:
            QMessageBox.warning(self, "שגיאה", f"לא ניתן לנגן צליל:\n{e}")

    def save_settings(self):
        """Save settings to JSON file"""
        try:
            import config_manager

            # Build settings dict
            settings = {
                "sound": {
                    "enabled": self.enable_sounds_cb.isChecked(),
                    "recording_start": self.sound_start_cb.isChecked(),
                    "recording_stop": self.sound_stop_cb.isChecked(),
                    "transcription_ready": self.sound_ready_cb.isChecked(),
                    "volume": self.volume_slider.value()
                },
                "vocabulary": {
                    "enabled": self.enable_vocab_cb.isChecked(),
                    "words": [word.strip() for word in self.vocab_text.toPlainText().split('\n') if word.strip()]
                },
                "performance": {
                    "mp3_compression": self.enable_mp3_cb.isChecked(),
                    "show_timer": self.show_timer_cb.isChecked()
                }
            }

            # Save to JSON
            if config_manager.save_settings(settings):
                QMessageBox.information(
                    self,
                    "✅ הצלחה",
                    "ההגדרות נשמרו בהצלחה!"
                )
                self.accept()
            else:
                QMessageBox.critical(
                    self,
                    "❌ שגיאה",
                    "לא ניתן לשמור הגדרות"
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ שגיאה",
                f"לא ניתן לשמור הגדרות:\n{e}"
            )


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    dialog = SettingsDialog()
    dialog.show()
    sys.exit(app.exec())
