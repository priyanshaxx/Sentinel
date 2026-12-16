
from fastapi import APIRouter, HTTPException, Query

from storage.database import (
    get_latest_metrics,
    get_metrics_history,
    get_metrics_summary
)

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Sentinel API"
    }


@router.get("/metrics/latest")
def latest_metrics():
    metrics = get_latest_metrics()

    if metrics is None:
        raise HTTPException(
            status_code=404,
            detail="No metrics available"
        )

    return metrics


@router.get("/metrics/history")
def metrics_history(limit: int = Query(default=100, ge=1, le=1000)):
    history = get_metrics_history(limit)
    return {
        "count": len(history),
        "data": history
    }

@router.get("/metrics/summary")
def metrics_summary():
    summary = get_metrics_summary()
    return summary