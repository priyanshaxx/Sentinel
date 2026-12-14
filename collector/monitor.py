##needs to monitor everything
import time
import psutil
import json

from collector.metrics import collect_metrics

old_net = psutil.net_io_counters()
old_time = time.time()
try:
    while True:
        
        time.sleep(2)

        new_net = psutil.net_io_counters()
        new_time = time.time()

        elapsed = new_time - old_time

        sent_diff = new_net.bytes_sent - old_net.bytes_sent
        recv_diff = new_net.bytes_recv - old_net.bytes_recv

        upload_speed = max(0, sent_diff) / (1024 ** 2 * elapsed)
        download_speed = max(0, recv_diff) / (1024 ** 2 * elapsed)

        metrics = collect_metrics(upload_speed, download_speed)

        old_time=new_time
        old_net=new_net

        # Save telemetry
        with open("telemetry.jsonl", "a") as file:
            file.write(json.dumps(metrics) + "\n")

        print(metrics)

except KeyboardInterrupt:
    print("\nSentinel monitoring stopped.")