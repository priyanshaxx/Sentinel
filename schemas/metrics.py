
from pydantic import BaseModel
from typing import Optional


class MetricResponse(BaseModel):
    id: int
    timestamp: str
    cpu_usage: Optional[float] = None
    ram_usage: Optional[float] = None
    disk_usage: Optional[float] = None
    upload_speed: Optional[float] = None
    download_speed: Optional[float] = None
    battery_percent: Optional[float] = None


class HistoryResponse(BaseModel):
    count: int
    data: list[MetricResponse]


class SummaryResponse(BaseModel):
    total_records: int
    avg_cpu: Optional[float] = None
    max_cpu: Optional[float] = None
    min_cpu: Optional[float] = None
    avg_ram: Optional[float] = None
    max_ram: Optional[float] = None
    min_ram: Optional[float] = None
    avg_disk: Optional[float] = None
    max_disk: Optional[float] = None
    min_disk: Optional[float] = None
