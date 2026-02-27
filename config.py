"""
project-wide configuration.
"""

import os

# ── PostgreSQL ──
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "trading_pipeline",
    "user": os.environ.get("DB_USER", "idong-yun"),
    "password": os.environ.get("DB_PASSWORD", ""),
}

# ── Binance WebSocket ──
BINANCE_WS_URL = "wss://stream.binance.com:9443/ws/btcusdt@trade"
BINANCE_SYMBOL = "BTCUSDT"

# ── Yahoo Finance ──
YAHOO_SYMBOL = "NQ=F"       # E-mini Nasdaq-100 futures
YAHOO_PERIOD = "1y"
YAHOO_INTERVAL = "1h"

# ── analytics params ──
VOLATILITY_WINDOW = 20
RISK_DAILY_LOSS_LIMIT = -2000
RISK_MAX_DRAWDOWN_PCT = 0.05

# ── benchmark ──
BENCHMARK_ITERATIONS = 10000
