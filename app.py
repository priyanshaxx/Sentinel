from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="Sentinel API",
    description="System Monitoring and Anomaly Detection Platform",
    version="1.0.0"
)

app.include_router(router)