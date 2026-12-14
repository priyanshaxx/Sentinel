##needs to monitor everything
import json
import time
from pathlib import Path
import psutil

from collector.metrics import collect_metrics

DEFAULT_LOG_PATH = Path(__file__).resolve().parent.parent / "telemetry.jsonl"


def start_monitoring(interval=2, output_path=DEFAULT_LOG_PATH):
    """Continuously sample system metrics and append JSONL records to output_path."""
    psutil.cpu_percent(interval=None)
    old_net = psutil.net_io_counters()
    old_time = time.monotonic()

    try:
        while True:
            time.sleep(interval)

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

            with open(output_path, "a", encoding="utf-8") as file:
                file.write(json.dumps(metrics) + "\n")

            print(metrics)

    except KeyboardInterrupt:
        print("\nSentinel monitoring stopped.")