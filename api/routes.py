
from fastapi import APIRouter, HTTPException, Query
import sqlite3

from storage.database import (
    get_latest_metrics,
    get_metrics_history,
    get_metrics_summary
)

from schemas.metrics import (
    MetricResponse,
    HistoryResponse,
    SummaryResponse
)

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Sentinel API"
    }


@router.get("/metrics/latest", response_model=MetricResponse)
def latest_metrics():
    try:
        metrics = get_latest_metrics()

        if metrics is None:
            raise HTTPException(
                status_code=404,
                detail="No metrics available"
            )

        return metrics

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Database error while retrieving metrics"
        )


@router.get("/metrics/history", response_model=HistoryResponse )
def metrics_history(limit: int = Query(default=100, ge=1, le=1000)):
    try:
        history = get_metrics_history(limit)

        return {
            "count": len(history),
            "data": history
        }

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Database error while retrieving metrics history"
        )

@router.get("/metrics/summary")
def metrics_summary():
    try:
        summary = get_metrics_summary()
        return summary

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Database error while retrieving metrics summary"
        )