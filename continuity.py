import psutil
import time
from datetime import datetime

def collect_metrics(upload_speed, download_speed):

    # CPU
    cpu_usage = psutil.cpu_percent(interval=None)

    # RAM
    memory = psutil.virtual_memory()

    # Disk
    disk = psutil.disk_usage("C:\\")
    try:
        disk = psutil.disk_usage("C:")

        disk_data = {
            "total_gb": round(disk.total / (1024 ** 3), 2),  
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "usage_percent": disk.percent
        }

    except (PermissionError, OSError):
        disk_data = None

    # Battery
    battery = psutil.sensors_battery()
    if battery is not None:
        battery_percent = battery.percent
        plugged_in = battery.power_plugged
    else:
        battery_percent = None
        plugged_in = None

    # Structured record
    metrics = {
        "timestamp": datetime.now().isoformat(),

        "cpu": {
            "usage_percent": cpu_usage
        },

        "memory": {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "usage_percent": memory.percent
        },

        "disk": disk_data,

        "network": {
            "upload_mb_s": upload_speed,
            "download_mb_s": download_speed
        },
        "battery": {
            "percentage": battery_percent,
            "plugged_in": plugged_in
        }
    }

    return metrics



import json

try:
    while True:
        old_net = psutil.net_io_counters()
        old_time = time.time()
        time.sleep(2)

        new_net = psutil.net_io_counters()
        new_time = time.time()

        elapsed = new_time - old_time

        sent_diff = new_net.bytes_sent - old_net.bytes_sent
        recv_diff = new_net.bytes_recv - old_net.bytes_recv

        upload_speed = max(0, sent_diff) / (1024 ** 2 * elapsed)
        download_speed = max(0, recv_diff) / (1024 ** 2 * elapsed)

        metrics = collect_metrics(upload_speed, download_speed)

        # Save telemetry
        with open("telemetry.jsonl", "a") as file:
            file.write(json.dumps(metrics) + "\n")

        print(metrics)

except KeyboardInterrupt:
    print("\nSentinel monitoring stopped.")