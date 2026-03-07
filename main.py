"""
Full pipeline entry point.

Run: python main.py
"""

import asyncio
import numpy as np
import pandas as pd

from config import YAHOO_SYMBOL
from database.db_manager import DatabaseManager
from data_ingestion.historical_loader import HistoricalLoader
from data_ingestion.websocket_client import BinanceWebSocketClient
from analytics.volatility import realized_volatility, volatility_by_hour
from analytics.pnl import PnLCalculator, calculate_pnl_series
from analytics.risk import RiskManager
from analytics.benchmarks import (
    benchmark_volatility_comparison,
    benchmark_pnl_comparison,
    format_benchmark_report
)


async def main():
    print("=" * 60)
    print("TRADING ANALYTICS PIPELINE")
    print("=" * 60)

    # 1. DB init
    print("\n[1/6] Initializing database...")
    db = DatabaseManager()
    db.initialize()

    # 2. NQ historical data
    print("\n[2/6] Loading NQ historical data from Yahoo Finance...")
    loader = HistoricalLoader()
    elapsed = loader.save_to_db(db, table="ohlcv_1h")
    print(f"       Loaded in {elapsed:.3f}s")

    # 3. Binance live trades (60s)
    print("\n[3/6] Collecting live BTC trades from Binance (60s)...")
    ws_client = BinanceWebSocketClient(buffer_size=100)

    async def on_buffer(trades):
        insert_time = db.insert_trades(trades)
        print(f"       Inserted {len(trades)} trades in {insert_time * 1000:.1f}ms")

    ws_client.on_buffer_full = on_buffer
    await ws_client.start(duration_seconds=60)

    ws_stats = ws_client.get_stats()
    print(f"       Total: {ws_stats['total_received']} msgs  |  "
          f"{ws_stats['msgs_per_second']} msgs/sec")

    # 4. Volatility analysis
    print("\n[4/6] Running volatility analysis on NQ data...")
    df = loader.get_dataframe()
    prices = df["Close"].values

    vol = realized_volatility(prices)
    valid_vol = vol[~np.isnan(vol)]
    current_vol = valid_vol[-1] if len(valid_vol) > 0 else 0.0
    print(f"       Current NQ realized vol (annualized): {current_vol:.4f}")

    nq_df = pd.DataFrame({"timestamp": df.index.to_list(), "close": df["Close"].values})
    hourly = volatility_by_hour(nq_df)
    peak_hour = max(hourly, key=hourly.get) if hourly else "N/A"
    print(f"       Highest vol hour (UTC): {peak_hour}:00")

    # 5. Benchmarks
    print("\n[5/6] Running benchmarks...")
    vol_bench = benchmark_volatility_comparison(prices)
    print(f"       Volatility: {vol_bench['summary']}")

    pnl_bench = benchmark_pnl_comparison(float(prices[-1]), prices)
    print(f"       P&L: vectorized is {pnl_bench['speedup']:.1f}x faster")

    query_result = db.query_with_benchmark(
        "SELECT * FROM ohlcv_1h WHERE symbol = %s ORDER BY timestamp DESC LIMIT 100",
        [YAHOO_SYMBOL]
    )
    print(f"       DB query (100 rows): {query_result['elapsed_ms']:.1f}ms")

    # 6. Summary
    print("\n[6/6] Summary")
    print("=" * 60)
    print(f"  NQ historical candles : {len(prices)}")
    print(f"  BTC live trades       : {ws_stats['total_received']}")
    print(f"  Ingestion throughput  : {ws_stats['msgs_per_second']} msgs/sec")
    print(f"  NQ realized vol       : {current_vol:.4f}")
    print(f"  Peak vol hour (UTC)   : {peak_hour}:00")
    print(f"  Vol calc speedup      : {vol_bench['speedup']:.1f}x (vectorized)")
    print(f"  P&L calc speedup      : {pnl_bench['speedup']:.1f}x (vectorized)")
    print(f"  DB query latency      : {query_result['elapsed_ms']:.1f}ms")
    print("=" * 60)

    db.close()
    print("\nDone. Start API server with:")
    print("  uvicorn api.server:app --reload --port 8000")


if __name__ == "__main__":
    asyncio.run(main())
