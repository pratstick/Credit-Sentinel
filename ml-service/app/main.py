"""API boundary for Sentinel's future graph-feature and model inference workloads."""
from datetime import UTC, datetime

from fastapi import FastAPI

app = FastAPI(title="TVS Credit Sentinel ML Service", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "service": "sentinel-ml-service",
        "status": "UP",
        "timestamp": datetime.now(UTC).isoformat(),
    }
