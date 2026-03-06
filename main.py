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
