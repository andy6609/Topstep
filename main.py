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
