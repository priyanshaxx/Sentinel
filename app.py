
from contextlib import asynccontextmanager
import logging
from threading import Event, Thread

from fastapi import FastAPI

from api.routes import router
from collector.monitor import start_monitoring
from storage.database import init_db

logger = logging.getLogger(__name__)

# Exceeds SQLite timeout (10s) + default collector interval (2s) for clean exit.
SHUTDOWN_TIMEOUT_SECONDS = 15.0


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()

    stop_event = Event()
    monitor_thread = Thread(
        target=start_monitoring,
        args=(stop_event,),
        daemon=False,
    )

    app.state.stop_event = stop_event
    app.state.monitor_thread = monitor_thread

    monitor_thread.start()
    logger.info("Monitor thread alive: %s", monitor_thread.is_alive())
    logger.info("Sentinel monitoring started.")

    try:
        yield
    finally:
        # Shutdown
        logger.info("Stopping Sentinel monitoring...")
        stop_event.set()
        monitor_thread.join(timeout=SHUTDOWN_TIMEOUT_SECONDS)

        if monitor_thread.is_alive():
            logger.error(
                "Monitor thread failed to stop within %.1fs.",
                SHUTDOWN_TIMEOUT_SECONDS,
            )
        else:
            logger.info("Sentinel shut down successfully.")


app = FastAPI(
    title="Sentinel API",
    description="System Monitoring and Anomaly Detection Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)
