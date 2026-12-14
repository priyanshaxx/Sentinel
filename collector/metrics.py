##neds to collect metrics
from datetime import datetime
import psutil

def collect_metrics(upload_speed, download_speed):
    """Collect current CPU, memory, disk, network, and battery metrics."""

    # CPU
    cpu_usage = psutil.cpu_percent(interval=None)

    # RAM
    memory = psutil.virtual_memory()

    # Disk
    try:
        disk = psutil.disk_usage("C:\\")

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