"""
Whisper Dictation - Standalone History Viewer
Opens as separate window, shows all transcriptions from SQLite database
"""
import sys
import os

# Fix encoding for Hebrew
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QListWidget, QListWidgetItem,
                             QTextEdit, QPushButton, QLabel, QLineEdit, QMessageBox, QProgressDialog)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QFont
import pyperclip
import time
import os
from openai import OpenAI

from history_db import HistoryDB

class AIImprovementThread(QThread):
    """Background thread for AI text improvement"""
    finished = pyqtSignal(str, str)  # improved_text, mode
    error = pyqtSignal(str)

    def __init__(self, text, mode):
        super().__init__()
        self.text = text
        self.mode = mode  # 'prompt' or 'human'
        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def run(self):
        try:
            if self.mode == 'prompt':
                system_prompt = """אתה מומחה לשיפור טקסט מוקלט לפרומפטים מקצועיים ל-AI.
קח את הדיבור החופשי של המשתמש והפוך אותו לפרומפט ברור ומובנה למערכות AI.
שמור על הכוונה המקורית אבל עשה אותו מדויק ואפקטיבי יותר.
השב רק עם הפרומפט המשופר, שום דבר אחר. MUST respond in Hebrew!"""

                user_prompt = f"שפר את הטקסט המוקלט הזה לפרומפט מקצועי ל-AI (חובה להשיב בעברית!):\n\n{self.text}"

            else:  # 'human'
                system_prompt = """אתה מומחה לשיפור טקסט מוקלט לתקשורת אנושית.
תקן דקדוק, שפר בהירות, והפוך את הטקסט למקצועי ומלוטש יותר.
שמור על הטון והמשמעות המקורית.
השב רק עם הטקסט המשופר, שום דבר אחר. MUST respond in Hebrew!"""

                user_prompt = f"שפר את הטקסט המוקלט הזה לתקשורת מקצועית (חובה להשיב בעברית!):\n\n{self.text}"

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Fast and cost-effective
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )

            improved_text = response.choices[0].message.content.strip()
            self.finished.emit(improved_text, self.mode)

        except Exception as e:
            self.error.emit(str(e))

class HistoryViewer(QMainWindow):
    """Standalone History Viewer with auto-refresh"""

    def __init__(self):
        super().__init__()
        self.db = HistoryDB()
        self.last_count = 0
        self.init_ui()
        self.load_history()

        # Auto-refresh every 2 seconds
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.auto_refresh)
        self.refresh_timer.start(2000)

        print("✅ History Viewer started with auto-refresh")

    def init_ui(self):
        self.setWindowTitle("🎤 Whisper Dictation - History")
        self.setGeometry(100, 100, 1100, 750)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Title
        title = QLabel("📝 Transcription History")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Auto-updates every 2 seconds")
        subtitle.setFont(QFont("Arial", 9))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666;")
        layout.addWidget(subtitle)

        # Search
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 Search:")
        search_label.setFont(QFont("Arial", 10))
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search transcriptions...")
        self.search_box.textChanged.connect(self.on_search)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_box)
        layout.addLayout(search_layout)

        # Content - List and Details side by side
        content_layout = QHBoxLayout()

        # Left side - List of transcriptions
        left_layout = QVBoxLayout()
        self.count_label = QLabel("All Transcriptions (0)")
        self.count_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        left_layout.addWidget(self.count_label)

        self.list_widget = QListWidget()
        self.list_widget.setFont(QFont("Arial", 10))
        self.list_widget.itemClicked.connect(self.on_item_selected)
        left_layout.addWidget(self.list_widget)

        content_layout.addLayout(left_layout, 1)

        # Right side - Details
        right_layout = QVBoxLayout()
        details_label = QLabel("📄 Transcription Details")
        details_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        right_layout.addWidget(details_label)

        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setFont(QFont("Arial", 12))
        right_layout.addWidget(self.details_text)

        # Rating buttons (V/X for user feedback)
        rating_layout = QHBoxLayout()

        rating_label = QLabel("דרג תמלול:")
        rating_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        rating_layout.addWidget(rating_label)

        self.good_btn = QPushButton("✓ טוב")
        self.good_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.good_btn.clicked.connect(self.mark_as_good)
        self.good_btn.setEnabled(False)
        self.good_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #45a049; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        rating_layout.addWidget(self.good_btn)

        self.bad_btn = QPushButton("✗ רע")
        self.bad_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.bad_btn.clicked.connect(self.mark_as_bad)
        self.bad_btn.setEnabled(False)
        self.bad_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #da190b; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        rating_layout.addWidget(self.bad_btn)

        rating_layout.addStretch()
        right_layout.addLayout(rating_layout)

        # Action buttons
        buttons_layout = QHBoxLayout()

        self.copy_btn = QPushButton("📋 Copy Text")
        self.copy_btn.setFont(QFont("Arial", 10))
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        self.copy_btn.setEnabled(False)
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #0b7dda; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        buttons_layout.addWidget(self.copy_btn)

        # AI Improvement buttons
        self.improve_prompt_btn = QPushButton("🤖 Improve Prompt")
        self.improve_prompt_btn.setFont(QFont("Arial", 10))
        self.improve_prompt_btn.clicked.connect(self.improve_as_prompt)
        self.improve_prompt_btn.setEnabled(False)
        self.improve_prompt_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #7B1FA2; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.improve_prompt_btn.setToolTip("Improve text for AI prompts")
        buttons_layout.addWidget(self.improve_prompt_btn)

        self.improve_text_btn = QPushButton("✨ Refine Text")
        self.improve_text_btn.setFont(QFont("Arial", 10))
        self.improve_text_btn.clicked.connect(self.improve_for_humans)
        self.improve_text_btn.setEnabled(False)
        self.improve_text_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #F57C00; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.improve_text_btn.setToolTip("Refine text for communication")
        buttons_layout.addWidget(self.improve_text_btn)

        self.export_btn = QPushButton("💾 Export All")
        self.export_btn.setFont(QFont("Arial", 10))
        self.export_btn.clicked.connect(self.export_all)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #0b7dda; }
        """)
        buttons_layout.addWidget(self.export_btn)

        # Settings button
        self.settings_btn = QPushButton("⚙️ הגדרות")
        self.settings_btn.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.settings_btn.clicked.connect(self.open_settings)
        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #455A64; }
        """)
        buttons_layout.addWidget(self.settings_btn)

        self.refresh_btn = QPushButton("🔄 Refresh Now")
        self.refresh_btn.setFont(QFont("Arial", 10))
        self.refresh_btn.clicked.connect(self.load_history)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #e68900; }
        """)
        buttons_layout.addWidget(self.refresh_btn)

        right_layout.addLayout(buttons_layout)
        content_layout.addLayout(right_layout, 2)

        layout.addLayout(content_layout)

        # Status bar
        self.statusBar().showMessage("Ready")

    def auto_refresh(self):
        """Auto-refresh silently when new entries detected"""
        current_count = self.db.get_count()
        if current_count != self.last_count:
            print(f"🔄 New entry detected! Refreshing... ({self.last_count} → {current_count})")
            self.load_history()

    def load_history(self):
        """Load all transcriptions from database"""
        self.list_widget.clear()
        entries = self.db.get_all()
        self.last_count = len(entries)

        self.count_label.setText(f"All Transcriptions ({len(entries)})")

        for entry in entries:
            # Format timestamp nicely
            timestamp = entry['timestamp'][:19].replace('T', ' ')

            # Text preview (first 50 chars)
            text_preview = entry['text'][:50]
            if len(entry['text']) > 50:
                text_preview += "..."

            # Create list item
            item_text = f"#{entry['id']} - {timestamp}\n{text_preview}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, entry)
            self.list_widget.addItem(item)

        # Auto-select the first item (latest entry) to show in details panel
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)
            first_item = self.list_widget.item(0)
            self.on_item_selected(first_item)

        # Update status bar
        current_time = time.strftime('%H:%M:%S')
        self.statusBar().showMessage(f"📊 Total: {len(entries)} transcriptions | Last updated: {current_time}")

    def on_item_selected(self, item):
        """Show details when item is clicked"""
        entry = item.data(Qt.ItemDataRole.UserRole)

        # Show rating status
        rating_emoji = ""
        if entry.get('rating', 0) == 1:
            rating_emoji = "✓ דירוג: טוב"
        elif entry.get('rating', 0) == -1:
            rating_emoji = "✗ דירוג: רע"
        else:
            rating_emoji = "○ לא דורג"

        details = f"""
╔══════════════════════════════════════════════════════════════╗
║  Entry #{entry['id']}  |  {rating_emoji}
╚══════════════════════════════════════════════════════════════╝

📅 Date: {entry['timestamp']}
🎤 Audio File: {entry['audio_file']}
⏱️  Duration: {entry['duration']:.2f} seconds
💾 File Size: {entry['size'] / 1024:.1f} KB
🗣️  Language: {entry['language']}

📝 Full Transcription:
{'─' * 62}

{entry['text']}

{'─' * 62}
        """.strip()

        self.details_text.setText(details)
        self.current_entry = entry
        self.copy_btn.setEnabled(True)
        self.improve_prompt_btn.setEnabled(True)
        self.improve_text_btn.setEnabled(True)
        self.good_btn.setEnabled(True)
        self.bad_btn.setEnabled(True)

    def mark_as_good(self):
        """Mark transcription as good (learning data)"""
        if hasattr(self, 'current_entry'):
            entry_id = self.current_entry['id']
            self.db.update_rating(entry_id, 1)  # 1 = good

            # Visual feedback
            self.good_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2E7D32;
                    color: white;
                    border: 3px solid #1B5E20;
                    padding: 8px 16px;
                    border-radius: 5px;
                }
            """)

            # Show message
            self.statusBar().showMessage(f"✓ Entry #{entry_id} marked as GOOD - will be used for learning!", 3000)

            # Reload to update display
            self.load_history()

    def mark_as_bad(self):
        """Mark transcription as bad (needs improvement)"""
        if hasattr(self, 'current_entry'):
            entry_id = self.current_entry['id']
            self.db.update_rating(entry_id, -1)  # -1 = bad

            # Visual feedback
            self.bad_btn.setStyleSheet("""
                QPushButton {
                    background-color: #C62828;
                    color: white;
                    border: 3px solid #B71C1C;
                    padding: 8px 16px;
                    border-radius: 5px;
                }
            """)

            # Show message
            self.statusBar().showMessage(f"✗ Entry #{entry_id} marked as BAD - will be improved!", 3000)

            # Reload to update display
            self.load_history()

    def copy_to_clipboard(self):
        """Copy selected text to clipboard"""
        if hasattr(self, 'current_entry'):
            text = self.current_entry['text']
            pyperclip.copy(text)

            # Show confirmation
            QMessageBox.information(
                self,
                "✅ Copied!",
                f"Text copied to clipboard!\n\nPress Ctrl+V to paste.\n\nPreview:\n{text[:150]}..."
            )
            print(f"✅ Copied to clipboard: {text}")

    def export_all(self):
        """Export all transcriptions to text file"""
        success = self.db.export_to_text()
        if success:
            QMessageBox.information(
                self,
                "✅ Export Complete!",
                "All transcriptions have been exported to:\n\ntranscriptions_export.txt"
            )
            print("✅ Exported all transcriptions")

    def open_settings(self):
        """Open settings dialog"""
        try:
            from settings_dialog import SettingsDialog
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ שגיאה",
                f"לא ניתן לפתוח הגדרות:\n{e}"
            )

    def on_search(self, query):
        """Search transcriptions"""
        if not query:
            self.load_history()
            return

        results = self.db.search(query)
        self.list_widget.clear()

        for entry in reversed(results):
            timestamp = entry['timestamp'][:19].replace('T', ' ')
            text_preview = entry['text'][:50]
            if len(entry['text']) > 50:
                text_preview += "..."

            item_text = f"#{entry['id']} - {timestamp}\n{text_preview}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, entry)
            self.list_widget.addItem(item)

        self.statusBar().showMessage(f"🔍 Found: {len(results)} results for '{query}'")

    def improve_as_prompt(self):
        """Improve selected text as AI prompt"""
        if not hasattr(self, 'current_entry'):
            return

        text = self.current_entry['text']

        # Show progress dialog (non-modal, cancellable)
        self.progress = QProgressDialog("AI is improving your text as a prompt...\n\nPlease wait...", "Cancel", 0, 0, self)
        self.progress.setWindowTitle("🤖 Improving Prompt...")
        self.progress.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress.setMinimumDuration(0)
        self.progress.setValue(0)
        self.progress.show()
        QApplication.processEvents()

        # Start AI improvement in background
        self.ai_thread = AIImprovementThread(text, 'prompt')
        self.ai_thread.finished.connect(self.on_ai_improved)
        self.ai_thread.error.connect(self.on_ai_error)
        self.progress.canceled.connect(self.on_ai_cancel)
        self.ai_thread.start()

    def improve_for_humans(self):
        """Refine selected text for human communication"""
        if not hasattr(self, 'current_entry'):
            return

        text = self.current_entry['text']

        # Show progress dialog (non-modal, cancellable)
        self.progress = QProgressDialog("AI is refining your text for communication...\n\nPlease wait...", "Cancel", 0, 0, self)
        self.progress.setWindowTitle("✨ Refining Text...")
        self.progress.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress.setMinimumDuration(0)
        self.progress.setValue(0)
        self.progress.show()
        QApplication.processEvents()

        # Start AI improvement in background
        self.ai_thread = AIImprovementThread(text, 'human')
        self.ai_thread.finished.connect(self.on_ai_improved)
        self.ai_thread.error.connect(self.on_ai_error)
        self.progress.canceled.connect(self.on_ai_cancel)
        self.ai_thread.start()

    def on_ai_improved(self, improved_text, mode):
        """Handle successful AI improvement"""
        if hasattr(self, 'progress'):
            self.progress.close()

        # Copy to clipboard
        pyperclip.copy(improved_text)

        mode_name = "Prompt" if mode == 'prompt' else "Text"

        # Show result dialog
        result_dialog = QMessageBox(self)
        result_dialog.setWindowTitle(f"✅ {mode_name} Improved!")
        result_dialog.setText(f"**Original:**\n{self.current_entry['text'][:100]}...\n\n**Improved:**\n{improved_text[:200]}...\n\n📋 **Copied to clipboard!** Press Ctrl+V to paste.")
        result_dialog.setDetailedText(f"Full improved text:\n\n{improved_text}")
        result_dialog.exec()

        print(f"✅ AI improved {mode_name}:")
        print(f"   Original: {self.current_entry['text']}")
        print(f"   Improved: {improved_text}")

    def on_ai_error(self, error):
        """Handle AI improvement error"""
        if hasattr(self, 'progress'):
            self.progress.close()

        QMessageBox.warning(
            self,
            "❌ AI Improvement Failed",
            f"Failed to improve text:\n\n{error}\n\nPlease check your OpenAI API key and internet connection."
        )
        print(f"❌ AI improvement error: {error}")

    def on_ai_cancel(self):
        """Handle AI improvement cancellation"""
        if hasattr(self, 'ai_thread') and self.ai_thread.isRunning():
            self.ai_thread.terminate()
            self.ai_thread.wait()
        print("❌ AI improvement canceled by user")

def main():
    print("=" * 70)
    print("  📝 Whisper Dictation - History Viewer")
    print("=" * 70)

    app = QApplication(sys.argv)
    app.setApplicationName("Whisper Dictation History")

    viewer = HistoryViewer()
    viewer.show()

    print("✅ History viewer is running!")
    print("=" * 70)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
