# Trading Analytics Pipeline

Real-time and historical market data pipeline for NQ futures and BTC/USDT.
Built for Topstep Combine trading and Schonfeld DMFI Technology internship portfolio.

## Architecture

```
[Binance WebSocket]       [Yahoo Finance REST]
   BTCUSDT live              NQ=F historical
        │                         │
        ▼                         ▼
     data_ingestion/  (async ingest, buffer, batch insert)
        │
        ▼
     database/  (PostgreSQL — trades, ohlcv_1m, ohlcv_1h, analytics_results)
        │
        ▼
     analytics/  (volatility, P&L, risk, benchmarks)
        │
        ▼
     api/server.py  (FastAPI — /prices, /pnl, /risk, /benchmarks)
```

## Setup

**Prerequisites:** Python 3.9+, PostgreSQL

```bash
# 1. create DB
createdb trading_pipeline

# 2. install deps
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. run the full pipeline (fetches data, runs benchmarks)
python main.py

# 4. start the API server
uvicorn api.server:app --reload --host 0.0.0.0 --port 8000
# API docs: http://localhost:8000/docs
```

## What it does

| Component | Description |
|---|---|
| `websocket_client.py` | Streams BTCUSDT trades from Binance via WebSocket (asyncio) |
| `historical_loader.py` | Fetches NQ=F 1-year hourly OHLCV from Yahoo Finance |
| `db_manager.py` | Connection pool, batch insert, indexed range queries |
| `volatility.py` | Realized vol (rolling log-return std), vectorized + naive |
| `pnl.py` | Position P&L tracker + vectorized series computation |
| `risk.py` | Daily loss limit, max drawdown, risk level (Topstep rules) |
| `benchmarks.py` | p50/p95/p99 latency, throughput, speedup comparisons |
| `api/server.py` | REST API — /prices, /analytics, /pnl, /risk, /benchmarks |

## Benchmark Results (sample)

```
Volatility (Vectorized/NumPy)
  Avg: 0.117ms   P99: 0.640ms   Throughput: 8562 ops/sec

Volatility (Naive/Loop)
  Avg: 15.494ms  P99: 19.233ms  Throughput: 64 ops/sec

Speedup: 132x
```

## API Endpoints

```
GET /prices/{symbol}?interval=1h&limit=100
GET /analytics/volatility/{symbol}?window=20
GET /pnl?symbol=NQ&entry_price=18000&current_price=18050&side=long&quantity=2
GET /risk?daily_pnl=-800&account_balance=50000
GET /benchmarks?data_size=1000
GET /health
```
