"""
Binance WebSocket client for real-time BTCUSDT trade stream.
"""

import asyncio
import json
import time
from datetime import datetime, timezone
from typing import List, Dict, Callable, Optional
import websockets

from config import BINANCE_WS_URL, BINANCE_SYMBOL


class BinanceWebSocketClient:

    def __init__(self, buffer_size: int = 100):
        self.buffer_size = buffer_size
        self.buffer: List[Dict] = []
        self.on_buffer_full: Optional[Callable] = None
        self.total_received = 0
        self.start_time = None
        self._reconnect_count = 0

    def _parse_trade(self, raw: dict) -> Dict:
        """Parse raw Binance trade stream message.

        Binance sends:
            "p" -> price (string), "q" -> quantity, "T" -> ms timestamp, "m" -> is_buyer_maker
        """
        return {
            "symbol": raw["s"],
            "price": float(raw["p"]),
            "quantity": float(raw["q"]),
            "timestamp": datetime.fromtimestamp(raw["T"] / 1000, tz=timezone.utc),
            "is_buyer_maker": raw["m"]
        }
