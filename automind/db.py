"""SQLite audit logging layer for AutoMind-Py."""

from __future__ import annotations

from contextlib import closing, contextmanager
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


DEFAULT_DB_PATH = Path.home() / ".automind" / "automind_audit.db"


class AuditDatabase:
    """Persists automation runs, hardware snapshots, and summary jobs in SQLite."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS automation_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_type TEXT NOT NULL,
                    target_path TEXT,
                    items_processed INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL,
                    metadata_json TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS system_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    os_name TEXT NOT NULL,
                    cpu_count INTEGER NOT NULL,
                    disk_total_gb REAL NOT NULL,
                    disk_free_gb REAL NOT NULL,
                    disk_used_pct REAL NOT NULL,
                    captured_at TEXT NOT NULL
                );
                """
            )

    def log_run(
        self,
        task_type: str,
        items_processed: int,
        status: str,
        target_path: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        payload = json.dumps(metadata or {})
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO automation_runs
                    (task_type, target_path, items_processed, status, metadata_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (task_type, target_path, items_processed, status, payload, now),
            )
            return int(cur.lastrowid)

    def log_snapshot(
        self,
        os_name: str,
        cpu_count: int,
        disk_total_gb: float,
        disk_free_gb: float,
        disk_used_pct: float,
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO system_snapshots
                    (os_name, cpu_count, disk_total_gb, disk_free_gb, disk_used_pct, captured_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (os_name, cpu_count, disk_total_gb, disk_free_gb, disk_used_pct, now),
            )
            return int(cur.lastrowid)

    def fetch_recent_runs(self, limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, task_type, target_path, items_processed, status, metadata_json, created_at
                FROM automation_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
