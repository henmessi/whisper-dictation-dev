"""
History Database Manager - Using SQLite for better performance
"""
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

import sqlite3
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

def get_app_data_dir():
    """Get application data directory (works with PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        app_dir = Path(os.path.expanduser("~")) / "AppData" / "Local" / "WhisperDictation"
    else:
        # Running as script
        app_dir = Path.cwd()

    # Create directory if it doesn't exist
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir

class HistoryDB:
    """SQLite-based history manager - professional and reliable"""

    def __init__(self, db_file: str = "whisper_history.db"):
        app_dir = get_app_data_dir()
        self.db_file = app_dir / db_file
        self.conn = None
        self.init_database()

    def init_database(self):
        """Initialize database and create tables"""
        self.conn = sqlite3.connect(str(self.db_file), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transcriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                audio_file TEXT NOT NULL,
                text TEXT NOT NULL,
                language TEXT DEFAULT 'he',
                duration REAL DEFAULT 0.0,
                size INTEGER DEFAULT 0,
                rating INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add rating column if it doesn't exist (for existing databases)
        try:
            cursor.execute("ALTER TABLE transcriptions ADD COLUMN rating INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # Column already exists
        self.conn.commit()
        print(f"✅ Database initialized: {self.db_file}")

    def add_entry(self, audio_file: str, text: str, language: str = "he") -> Dict:
        """Add a new transcription entry"""
        cursor = self.conn.cursor()

        duration = self._get_audio_duration(audio_file)
        size = self._get_file_size(audio_file)
        timestamp = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO transcriptions (timestamp, audio_file, text, language, duration, size)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, audio_file, text, language, duration, size))

        self.conn.commit()
        entry_id = cursor.lastrowid

        print(f"✅ Saved to database: #{entry_id}")

        return {
            "id": entry_id,
            "timestamp": timestamp,
            "audio_file": audio_file,
            "text": text,
            "language": language,
            "duration": duration,
            "size": size
        }

    def get_all(self) -> List[Dict]:
        """Get all transcriptions ordered by newest first"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transcriptions ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_latest(self, n: int = 10) -> List[Dict]:
        """Get latest N transcriptions"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transcriptions ORDER BY id DESC LIMIT ?", (n,))
        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, entry_id: int) -> Optional[Dict]:
        """Get transcription by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transcriptions WHERE id = ?", (entry_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def search(self, query: str) -> List[Dict]:
        """Search in transcriptions"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM transcriptions WHERE text LIKE ? ORDER BY id DESC",
            (f"%{query}%",)
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_count(self) -> int:
        """Get total count of transcriptions"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transcriptions")
        return cursor.fetchone()[0]

    def update_rating(self, entry_id: int, rating: int) -> bool:
        """
        Update rating for a transcription
        rating: 1 for good (✓), -1 for bad (✗), 0 for neutral
        """
        cursor = self.conn.cursor()
        cursor.execute("UPDATE transcriptions SET rating = ? WHERE id = ?", (rating, entry_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_good_transcriptions(self) -> List[Dict]:
        """Get all transcriptions rated as good (for learning)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transcriptions WHERE rating = 1 ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_bad_transcriptions(self) -> List[Dict]:
        """Get all transcriptions rated as bad (for improvement)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transcriptions WHERE rating = -1 ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]

    def delete_entry(self, entry_id: int) -> bool:
        """Delete a transcription"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM transcriptions WHERE id = ?", (entry_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def export_to_text(self, output_file: str = "transcriptions_export.txt") -> bool:
        """Export all transcriptions to text file"""
        try:
            entries = self.get_all()
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("=" * 70 + "\n")
                f.write("  Whisper Dictation - All Transcriptions\n")
                f.write(f"  Total: {len(entries)} entries\n")
                f.write("=" * 70 + "\n\n")

                for entry in reversed(entries):  # Oldest first for export
                    f.write(f"ID: {entry['id']}\n")
                    f.write(f"Date: {entry['timestamp']}\n")
                    f.write(f"Duration: {entry['duration']:.2f}s\n")
                    f.write(f"Text: {entry['text']}\n")
                    f.write("-" * 70 + "\n\n")

            print(f"✅ Exported {len(entries)} entries to: {output_file}")
            return True
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return False

    def _get_audio_duration(self, audio_file: str) -> float:
        """Get audio file duration"""
        try:
            import wave
            with wave.open(audio_file, 'r') as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                return frames / float(rate)
        except:
            return 0.0

    def _get_file_size(self, audio_file: str) -> int:
        """Get file size in bytes"""
        try:
            return Path(audio_file).stat().st_size
        except:
            return 0

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# Migration tool: JSON → SQLite
def migrate_from_json():
    """Migrate existing JSON history to SQLite"""
    import json

    json_file = Path("history.json")
    if not json_file.exists():
        print("No history.json found - nothing to migrate")
        return

    print("📦 Migrating from JSON to SQLite...")

    db = HistoryDB()

    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            entries = json.load(f)

        for entry in entries:
            db.add_entry(
                audio_file=entry['audio_file'],
                text=entry['text'],
                language=entry.get('language', 'he')
            )

        print(f"✅ Migrated {len(entries)} entries successfully!")

        # Backup JSON file
        import shutil
        backup_file = "history.json.backup"
        shutil.copy(json_file, backup_file)
        print(f"✅ Backed up JSON to: {backup_file}")

    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Test
    print("Testing HistoryDB...")
    db = HistoryDB()

    # Migrate if JSON exists
    migrate_from_json()

    print(f"\nTotal entries: {db.get_count()}")
    print("\nLatest 5:")
    for entry in db.get_latest(5):
        print(f"  #{entry['id']}: {entry['text'][:50]}...")
