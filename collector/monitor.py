##needs to monitor everything
import logging
import time
from pathlib import Path
import psutil

from collector.metrics import collect_metrics
from storage.database import insert_metrics

DEFAULT_LOG_PATH = Path(__file__).resolve().parent.parent / "telemetry.jsonl"

logger = logging.getLogger(__name__)


def start_monitoring(stop_event, interval=2, output_path=DEFAULT_LOG_PATH):
    """Continuously collect and store system metrics until shutdown is requested."""
    logger.info("Sentinel monitoring started (interval=%ss).", interval)

    try:
        psutil.cpu_percent(interval=None)
        old_net = psutil.net_io_counters()
        old_time = time.monotonic()

        while not stop_event.is_set():
            if stop_event.wait(interval):
                break

            try:
                new_net = psutil.net_io_counters()
                new_time = time.monotonic()
                elapsed = new_time - old_time

                if elapsed > 0:
                    sent_diff = new_net.bytes_sent - old_net.bytes_sent
                    recv_diff = new_net.bytes_recv - old_net.bytes_recv

                    upload_speed = max(0, sent_diff) / (1024 ** 2 * elapsed)
                    download_speed = max(0, recv_diff) / (1024 ** 2 * elapsed)
                else:
                    upload_speed = 0.0
                    download_speed = 0.0

                metrics = collect_metrics(upload_speed, download_speed)

                old_time = new_time
                old_net = new_net

                insert_metrics(metrics)
            except Exception:
                logger.exception("Error during telemetry collection iteration.")
    finally:
        logger.info("Sentinel monitoring stopped.")
