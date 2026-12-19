
from contextlib import contextmanager
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sentinel.db"
DB_TIMEOUT_SECONDS = 10.0


@contextmanager
def _get_connection(row_factory=None):
    """Yield a SQLite connection with commit/rollback and guaranteed close."""
    conn = sqlite3.connect(DB_PATH, timeout=DB_TIMEOUT_SECONDS)
    if row_factory is not None:
        conn.row_factory = row_factory
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with _get_connection() as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cpu_usage REAL,
                ram_usage REAL,
                disk_usage REAL,
                upload_speed REAL,
                download_speed REAL,
                battery_percent REAL
            )
        """)


def insert_metrics(snapshot):
    disk = snapshot.get("disk")
    disk_usage = disk["usage_percent"] if disk is not None else None

    with _get_connection() as conn:
        conn.execute("""
            INSERT INTO metrics (
                timestamp,
                cpu_usage,
                ram_usage,
                disk_usage,
                upload_speed,
                download_speed,
                battery_percent
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot["timestamp"],
            snapshot["cpu"]["usage_percent"],
            snapshot["memory"]["usage_percent"],
            disk_usage,
            snapshot["network"]["upload_mb_s"],
            snapshot["network"]["download_mb_s"],
            snapshot["battery"]["percentage"]
        ))


def get_latest_metrics():
    with _get_connection(row_factory=sqlite3.Row) as conn:
        cursor = conn.execute("""
            SELECT *
            FROM metrics
            ORDER BY id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()

        return dict(row) if row else None


def get_metrics_history(limit=100):
    with _get_connection(row_factory=sqlite3.Row) as conn:
        cursor = conn.execute("""
            SELECT *
            FROM metrics
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]


def get_metrics_summary():
    with _get_connection() as conn:
        cursor = conn.execute("""
            SELECT
                COUNT(*) AS total_records,
                AVG(cpu_usage) AS avg_cpu,
                MAX(cpu_usage) AS max_cpu,
                MIN(cpu_usage) AS min_cpu,
                AVG(ram_usage) AS avg_ram,
                MAX(ram_usage) AS max_ram,
                MIN(ram_usage) AS min_ram,
                AVG(disk_usage) AS avg_disk,
                MAX(disk_usage) AS max_disk,
                MIN(disk_usage) AS min_disk
            FROM metrics
        """)

        return dict(zip(
            [column[0] for column in cursor.description],
            cursor.fetchone()
        ))



