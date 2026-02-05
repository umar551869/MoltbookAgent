import sqlite3
import json
import time
import os

DB_PATH = "agent_activity.db"

class ActivityLogger:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                event_type TEXT,
                summary TEXT,
                details TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def log(self, event_type: str, summary: str, details: dict = None):
        """
        Logs an event to the database.
        event_type: 'OBSERVE', 'DECISION', 'ACTION', 'SYSTEM'
        summary: Short readable description
        details: Dictionary with full data
        """
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''
                INSERT INTO activity_logs (timestamp, event_type, summary, details)
                VALUES (?, ?, ?, ?)
            ''', (time.time(), event_type, summary, json.dumps(details or {})))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Failed to log activity: {e}")

    def get_recent_logs(self, limit=50):
        try:
            conn = sqlite3.connect(self.db_path)
            # Use row_factory to get dict-like access if needed, but simple fetchall is fine for pandas
            query = "SELECT timestamp, event_type, summary, details FROM activity_logs ORDER BY id DESC LIMIT ?"
            cursor = conn.cursor()
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            conn.close()
            return rows
        except Exception:
            return []

    def clear_logs(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("DELETE FROM activity_logs")
        conn.commit()
        conn.close()
