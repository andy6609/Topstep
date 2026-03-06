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


@app.get("/risk")
async def get_risk(
    daily_pnl: float = Query(..., description="Today's P&L ($)"),
    account_balance: float = Query(50000)
):
    """Risk metrics against Topstep limits.

    Example: GET /risk?daily_pnl=-800&account_balance=50000
    """
    import numpy as np
    from analytics.risk import RiskManager
    rm = RiskManager()
    equity = np.array([account_balance, account_balance + daily_pnl])
    m = rm.evaluate(daily_pnl, equity)
    return {
        "daily_pnl": m.daily_pnl,
        "daily_loss_limit": m.daily_loss_limit,
        "daily_loss_remaining": m.daily_loss_remaining,
        "daily_loss_used_pct": m.daily_loss_used_pct,
        "risk_level": m.risk_level,
        "is_limit_breached": m.is_limit_breached,
        "max_drawdown_pct": m.max_drawdown_pct
    }


@app.get("/benchmarks")
async def get_benchmarks(
    data_size: int = Query(1000)
):
    """Run live benchmarks and return results."""
    import numpy as np
    from analytics.benchmarks import benchmark_volatility_comparison, benchmark_pnl_comparison
    prices = np.random.uniform(18000, 19000, data_size)
    vol = benchmark_volatility_comparison(prices)
    pnl = benchmark_pnl_comparison(float(prices[0]), prices)
    return {
        "data_size": data_size,
        "volatility_speedup": vol["speedup"],
        "volatility_summary": vol["summary"],
        "pnl_speedup": pnl["speedup"],
        "vec_vol_p99_ms": vol["vectorized"].p99_ms,
    }


@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
