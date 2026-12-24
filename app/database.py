import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional

DB_PATH = Path("ytm_sorter_cache.db")


class CacheDB:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS track_cache (
                    video_id TEXT PRIMARY KEY,
                    title TEXT,
                    artists_json TEXT,
                    detected_language TEXT,
                    confidence INTEGER,
                    signal_source TEXT,
                    record_label TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def get_track(self, video_id: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM track_cache WHERE video_id = ?", (video_id,)
            ).fetchone()
            return dict(row) if row else None

    def save_track(
        self,
        video_id: str,
        title: str,
        artists: list[str],
        detected_language: Optional[str],
        confidence: int,
        signal_source: str,
        record_label: Optional[str] = None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO track_cache
                    (video_id, title, artists_json, detected_language, confidence, signal_source, record_label)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(video_id) DO UPDATE SET
                    detected_language = excluded.detected_language,
                    confidence = excluded.confidence,
                    signal_source = excluded.signal_source,
                    record_label = excluded.record_label,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    video_id,
                    title,
                    json.dumps(artists),
                    detected_language,
                    confidence,
                    signal_source,
                    record_label,
                ),
            )