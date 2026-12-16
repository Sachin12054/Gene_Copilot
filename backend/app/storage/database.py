import sqlite3
import os
from backend.app.config import settings

def get_connection():
    os.makedirs(os.path.dirname(settings.DB_PATH), exist_ok=True)
    conn = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analyses (
        run_id TEXT PRIMARY KEY,
        filename TEXT NOT NULL,
        file_size_bytes INTEGER NOT NULL,
        assembly TEXT NOT NULL,
        status TEXT NOT NULL,
        total_variants INTEGER DEFAULT 0,
        high_priority_count INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        completed_at TEXT,
        error_message TEXT,
        result_json_path TEXT,
        result_csv_path TEXT
    );
    """)
    conn.commit()
    conn.close()
