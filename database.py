import sqlite3
from pathlib import Path
from datetime import datetime


class MusicDatabase:
    """Very small SQLite wrapper used to store songs and a simple log.

    This is intentionally simple for educational use in a data structures project.
    """

    def __init__(self, db_path: str = "music_data.db"):
        self.db_path = Path(db_path)
        self._ensure_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _ensure_db(self):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS songs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    detail TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    # -------- Songs operations --------
    def load_songs(self):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT title FROM songs ORDER BY id ASC")
            rows = cur.fetchall()
            return [r[0] for r in rows]
        finally:
            conn.close()

    def add_song(self, title: str):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("INSERT OR IGNORE INTO songs(title) VALUES (?)", (title,))
            conn.commit()
        finally:
            conn.close()

    def remove_song(self, title: str):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM songs WHERE title = ?", (title,))
            conn.commit()
        finally:
            conn.close()

    def clear_songs(self):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM songs")
            conn.commit()
        finally:
            conn.close()

    # -------- Logs operations --------
    def add_log(self, action: str, detail: str = ""):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO logs(action, detail, created_at) VALUES (?, ?, ?)",
                (action, detail, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        finally:
            conn.close()

    def get_logs(self, limit: int = 100):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT action, detail, created_at FROM logs ORDER BY id DESC LIMIT ?",
                (limit,),
            )
            rows = cur.fetchall()
            # newest first
            return rows
        finally:
            conn.close()
