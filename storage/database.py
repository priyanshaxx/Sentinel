
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sentinel.db"




def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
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

        conn.commit()



def insert_metrics(snapshot):
    with sqlite3.connect(DB_PATH) as conn:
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
            snapshot["disk"]["usage_percent"],
            snapshot["network"]["upload_mb_s"],
            snapshot["network"]["download_mb_s"],
            snapshot["battery"]["percentage"]
        ))

def get_latest_metrics():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.execute("""
            SELECT *
            FROM metrics
            ORDER BY id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()

        return dict(row) if row else None

def get_metrics_history(limit=100):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.execute("""
            SELECT *
            FROM metrics
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

def get_metrics_summary():
    with sqlite3.connect(DB_PATH) as conn:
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



