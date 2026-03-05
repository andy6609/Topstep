"""
FastAPI REST API.
"""

from fastapi import FastAPI
from datetime import datetime

app = FastAPI(
    title="Trading Analytics Pipeline API",
    description="NQ Futures & Crypto analytics — prices, P&L, risk, benchmarks",
    version="1.0.0"
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
