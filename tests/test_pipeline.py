"""
Integration tests for DB pipeline.
Requires a running PostgreSQL instance with trading_pipeline DB.
"""

import sys
import os
import pytest
import numpy as np
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def test_db_manager_import():
    from database.db_manager import DatabaseManager
    assert DatabaseManager is not None


def test_historical_loader_import():
    from data_ingestion.historical_loader import HistoricalLoader
    assert HistoricalLoader is not None


def test_websocket_client_import():
    from data_ingestion.websocket_client import BinanceWebSocketClient
    c = BinanceWebSocketClient(buffer_size=50)
    assert c.buffer_size == 50


def test_parse_trade():
    from data_ingestion.websocket_client import BinanceWebSocketClient
    client = BinanceWebSocketClient()
    raw = {
        "s": "BTCUSDT",
        "p": "67234.50",
        "q": "0.001",
        "T": 1709001234567,
        "m": True
    }
    trade = client._parse_trade(raw)
    assert trade["symbol"] == "BTCUSDT"
    assert trade["price"] == 67234.50
    assert trade["quantity"] == 0.001
    assert trade["is_buyer_maker"] is True


def test_benchmark_runner():
    from analytics.benchmarks import run_benchmark
    result = run_benchmark("test", lambda: sum(range(100)), iterations=50, warmup=5)
    assert result.avg_ms > 0
    assert result.p99_ms >= result.p50_ms
    assert result.throughput > 0
