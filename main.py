
from storage.database import init_db
from collector.monitor import start_monitoring

if __name__ == "__main__":
    init_db()
    start_monitoring()