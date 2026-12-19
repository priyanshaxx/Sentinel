import asyncio
import logging
from threading import Event, Thread

import pytest
from fastapi.testclient import TestClient

import app as app_module
from app import app


def test_lifespan_initializes_db_and_starts_single_thread(monkeypatch, caplog):
    call_order = []
    started_event = Event()
    stopped_event = Event()
    created_threads = []
    real_thread_cls = Thread

    def fake_init_db():
        call_order.append("init_db")

    def fake_start_monitoring(stop_event):
        assert "init_db" in call_order
        call_order.append("start_monitoring")
        started_event.set()
        stop_event.wait(timeout=2.0)
        stopped_event.set()

    def spy_thread(*args, **kwargs):
        thread = real_thread_cls(*args, **kwargs)
        created_threads.append(thread)
        return thread

    monkeypatch.setattr(app_module, "init_db", fake_init_db)
    monkeypatch.setattr(app_module, "start_monitoring", fake_start_monitoring)
    monkeypatch.setattr(app_module, "Thread", spy_thread)

    with caplog.at_level(logging.INFO, logger=app_module.__name__):
        with TestClient(app) as client:
            assert started_event.wait(timeout=2.0)
            assert len(created_threads) == 1
            assert isinstance(app.state.stop_event, Event)
            assert not app.state.stop_event.is_set()
            assert app.state.monitor_thread is created_threads[0]
            assert app.state.monitor_thread.is_alive()

            response = client.get("/health")
            assert response.status_code == 200

    assert call_order == ["init_db", "start_monitoring"]
    assert app.state.stop_event.is_set()
    assert stopped_event.is_set()
    assert not app.state.monitor_thread.is_alive()
    assert "Sentinel monitoring started." in caplog.text
    assert "Sentinel shut down successfully." in caplog.text
    assert not any(rec.levelno >= logging.ERROR for rec in caplog.records)


def test_lifespan_logs_error_if_thread_does_not_stop(monkeypatch, caplog):
    started_event = Event()
    release_thread = Event()

    def unresponsive_monitor(stop_event):
        started_event.set()
        release_thread.wait(timeout=2.0)

    monkeypatch.setattr(app_module, "init_db", lambda: None)
    monkeypatch.setattr(app_module, "start_monitoring", unresponsive_monitor)
    monkeypatch.setattr(app_module, "SHUTDOWN_TIMEOUT_SECONDS", 0.05)

    try:
        with caplog.at_level(logging.INFO, logger=app_module.__name__):
            with TestClient(app):
                assert started_event.wait(timeout=2.0)

        assert app.state.stop_event.is_set()
        assert app.state.monitor_thread.is_alive()
        assert "Sentinel shut down successfully." not in caplog.text
        error_records = [rec for rec in caplog.records if rec.levelno == logging.ERROR]
        assert len(error_records) == 1
        assert "failed to stop" in error_records[0].message.lower()
    finally:
        release_thread.set()
        app.state.monitor_thread.join(timeout=2.0)


def test_lifespan_cleanup_runs_on_exception(monkeypatch, caplog):
    started_event = Event()
    stopped_event = Event()

    def fake_start_monitoring(stop_event):
        started_event.set()
        stop_event.wait(timeout=2.0)
        stopped_event.set()

    monkeypatch.setattr(app_module, "init_db", lambda: None)
    monkeypatch.setattr(app_module, "start_monitoring", fake_start_monitoring)

    async def run_lifespan_with_error():
        async with app_module.lifespan(app):
            assert started_event.wait(timeout=2.0)
            raise RuntimeError("simulated lifespan body failure")

    with caplog.at_level(logging.INFO, logger=app_module.__name__):
        with pytest.raises(RuntimeError, match="simulated lifespan body failure"):
            asyncio.run(run_lifespan_with_error())

    assert app.state.stop_event.is_set()
    assert stopped_event.is_set()
    assert not app.state.monitor_thread.is_alive()
    assert "Stopping Sentinel monitoring..." in caplog.text
    assert "Sentinel shut down successfully." in caplog.text
