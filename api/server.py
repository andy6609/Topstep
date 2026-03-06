"""
FastAPI REST API.
"""

from fastapi import FastAPI, Query
from datetime import datetime
from typing import Optional

app = FastAPI(
    title="Trading Analytics Pipeline API",
    description="NQ Futures & Crypto analytics — prices, P&L, risk, benchmarks",
    version="1.0.0"
)


@app.get("/prices/{symbol}")
async def get_prices(
    symbol: str,
    interval: str = Query("1h", description="1m or 1h"),
    limit: int = Query(100, description="Number of candles"),
    start: Optional[str] = Query(None),
    end: Optional[str] = Query(None)
):
    """OHLCV price data. Connect DatabaseManager to serve real data."""
    return {"symbol": symbol, "interval": interval, "limit": limit,
            "message": "connect db to serve real data"}


@app.get("/pnl")
async def get_pnl(
    symbol: str = Query("NQ"),
    entry_price: float = Query(...),
    current_price: float = Query(...),
    side: str = Query("long"),
    quantity: int = Query(1)
):
    """Calculate P&L for a position.

    Example: GET /pnl?symbol=NQ&entry_price=18000&current_price=18050&side=long&quantity=2
    """
    from analytics.pnl import PnLCalculator
    calc = PnLCalculator()
    calc.open_position(symbol, side, entry_price, quantity)
    return calc.calculate(current_price)


@app.get("/analytics/volatility/{symbol}")
async def get_volatility(
    symbol: str,
    window: int = Query(20, description="Rolling window in bars")
):
    return {"symbol": symbol, "window": window,
            "message": "connect analytics engine to serve real data"}


@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
