import logging
import sqlite3
from threading import Event
from types import SimpleNamespace

import pytest

from collector import monitor
from storage import database


def _sample_snapshot(timestamp="2026-12-19T15:00:00", disk_usage=42.5):
    disk = (
        {"total_gb": 100.0, "used_gb": disk_usage, "usage_percent": disk_usage}
        if disk_usage is not None
        else None
    )
    return {
        "timestamp": timestamp,
        "cpu": {"usage_percent": 15.5},
        "memory": {
            "total_gb": 16.0,
            "used_gb": 8.0,
            "available_gb": 8.0,
            "usage_percent": 50.0,
        },
        "disk": disk,
        "network": {"upload_mb_s": 0.25, "download_mb_s": 1.5},
        "battery": {"percentage": 85.0, "plugged_in": True},
    }


def test_init_db_enables_wal_and_preserves_data(tmp_path, monkeypatch):
    db_file = tmp_path / "test_sentinel.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)

    database.init_db()
    database.insert_metrics(_sample_snapshot("2026-12-19T15:00:00", disk_usage=33.3))

    # Re-running init_db must keep WAL mode and preserve existing records.
    database.init_db()

    with database._get_connection() as conn:
        mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]

    assert mode.lower() == "wal"
    latest = database.get_latest_metrics()
    assert latest is not None
    assert latest["disk_usage"] == 33.3


def test_insert_metrics_missing_disk_stores_null(tmp_path, monkeypatch):
    db_file = tmp_path / "test_sentinel.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db()

    database.insert_metrics(_sample_snapshot("2026-12-19T15:01:00", disk_usage=None))

    latest = database.get_latest_metrics()
    assert latest is not None
    assert latest["timestamp"] == "2026-12-19T15:01:00"
    assert latest["cpu_usage"] == 15.5
    assert latest["ram_usage"] == 50.0
    assert latest["disk_usage"] is None
    assert latest["upload_speed"] == 0.25
    assert latest["download_speed"] == 1.5
    assert latest["battery_percent"] == 85.0


def test_database_operations_work_together(tmp_path, monkeypatch):
    db_file = tmp_path / "test_sentinel.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db()

    database.insert_metrics(_sample_snapshot("2026-12-19T15:00:00", disk_usage=40.0))
    database.insert_metrics(_sample_snapshot("2026-12-19T15:00:02", disk_usage=None))

    latest = database.get_latest_metrics()
    assert latest["timestamp"] == "2026-12-19T15:00:02"
    assert latest["disk_usage"] is None

    history = database.get_metrics_history(limit=10)
    assert len(history) == 2
    assert history[0]["timestamp"] == "2026-12-19T15:00:02"
    assert history[1]["disk_usage"] == 40.0

    summary = database.get_metrics_summary()
    assert summary["total_records"] == 2
    assert summary["avg_cpu"] == 15.5
    assert summary["avg_disk"] == 40.0


def test_database_connections_closed_on_success_and_rollback(tmp_path, monkeypatch):
    db_file = tmp_path / "test_sentinel.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)

    real_connect = sqlite3.connect
    tracked_conns = []

    class TrackingConnection:
        def __init__(self, inner):
            self._inner = inner
            self.closed = False

        @property
        def row_factory(self):
            return self._inner.row_factory

        @row_factory.setter
        def row_factory(self, value):
            self._inner.row_factory = value

        def close(self):
            self.closed = True
            return self._inner.close()

        def __enter__(self):
            self._inner.__enter__()
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            return self._inner.__exit__(exc_type, exc_val, exc_tb)

        def __getattr__(self, name):
            return getattr(self._inner, name)

    def fake_connect(*args, **kwargs):
        assert kwargs.get("timeout") == database.DB_TIMEOUT_SECONDS
        wrapped = TrackingConnection(real_connect(*args, **kwargs))
        tracked_conns.append(wrapped)
        return wrapped

    monkeypatch.setattr(database.sqlite3, "connect", fake_connect)

    database.init_db()
    database.insert_metrics(_sample_snapshot())
    database.get_latest_metrics()
    database.get_metrics_history()
    database.get_metrics_summary()

    assert len(tracked_conns) == 5
    assert all(conn.closed for conn in tracked_conns)

    # Trigger an exception mid-transaction to verify rollback and close still occur.
    with pytest.raises(RuntimeError):
        with database._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO metrics (
                    timestamp, cpu_usage, ram_usage, disk_usage,
                    upload_speed, download_speed, battery_percent
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ("2026-12-19T15:05:00", 1.0, 1.0, 1.0, 0.0, 0.0, 50.0),
            )
            raise RuntimeError("abort transaction")

    assert len(tracked_conns) == 6
    assert tracked_conns[-1].closed is True
    assert database.get_metrics_summary()["total_records"] == 1


def _mock_net_counters(monkeypatch):
    counter = {"n": 0}

    def fake_net():
        counter["n"] += 1
        return SimpleNamespace(
            bytes_sent=counter["n"] * 1024,
            bytes_recv=counter["n"] * 2048,
        )

    monkeypatch.setattr(monitor.psutil, "cpu_percent", lambda interval=None: 10.0)
    monkeypatch.setattr(monitor.psutil, "net_io_counters", fake_net)


def test_start_monitoring_continues_after_collection_failure(monkeypatch, caplog):
    _mock_net_counters(monkeypatch)
    stop_event = Event()
    inserted = []
    attempts = {"count": 0}

    def flaky_collect(upload_speed, download_speed):
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise RuntimeError("simulated collection failure")
        return _sample_snapshot(disk_usage=None)

    def fake_insert(snapshot):
        inserted.append(snapshot)
        stop_event.set()

    monkeypatch.setattr(monitor, "collect_metrics", flaky_collect)
    monkeypatch.setattr(monitor, "insert_metrics", fake_insert)

    with caplog.at_level(logging.INFO, logger=monitor.__name__):
        monitor.start_monitoring(stop_event, interval=0.01)

    assert attempts["count"] == 2
    assert len(inserted) == 1
    assert any("started" in rec.message.lower() for rec in caplog.records)
    assert any("stopped" in rec.message.lower() for rec in caplog.records)
    error_records = [rec for rec in caplog.records if rec.levelno == logging.ERROR]
    assert len(error_records) == 1
    assert error_records[0].exc_info is not None
    assert "simulated collection failure" in caplog.text


def test_start_monitoring_continues_after_insert_failure(monkeypatch, caplog):
    _mock_net_counters(monkeypatch)
    stop_event = Event()
    inserted = []
    attempts = {"count": 0}

    monkeypatch.setattr(
        monitor,
        "collect_metrics",
        lambda up, down: _sample_snapshot(),
    )

    def flaky_insert(snapshot):
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise sqlite3.OperationalError("database is locked")
        inserted.append(snapshot)
        stop_event.set()

    monkeypatch.setattr(monitor, "insert_metrics", flaky_insert)

    with caplog.at_level(logging.INFO, logger=monitor.__name__):
        monitor.start_monitoring(stop_event, interval=0.01)

    assert attempts["count"] == 2
    assert len(inserted) == 1
    error_records = [rec for rec in caplog.records if rec.levelno == logging.ERROR]
    assert len(error_records) == 1
    assert error_records[0].exc_info is not None
    assert "database is locked" in caplog.text


def test_start_monitoring_respects_stop_event(monkeypatch, caplog):
    _mock_net_counters(monkeypatch)
    stop_event = Event()
    stop_event.set()

    called = {"collect": False}
    monkeypatch.setattr(
        monitor,
        "collect_metrics",
        lambda up, down: called.__setitem__("collect", True),
    )

    with caplog.at_level(logging.INFO, logger=monitor.__name__):
        monitor.start_monitoring(stop_event, interval=2)

    assert called["collect"] is False
    assert any("started" in rec.message.lower() for rec in caplog.records)
    assert any("stopped" in rec.message.lower() for rec in caplog.records)
