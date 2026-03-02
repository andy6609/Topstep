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

    async def start(self, duration_seconds: int = None):
        """Connect and stream trades with auto-reconnect on failure."""
        self.start_time = time.perf_counter()

        while True:
            try:
                async with websockets.connect(BINANCE_WS_URL) as ws:
                    print(f"[WS] Connected to {BINANCE_SYMBOL} stream")
                    self._reconnect_count = 0

                    async for message in ws:
                        raw = json.loads(message)
                        trade = self._parse_trade(raw)
                        self.buffer.append(trade)
                        self.total_received += 1

                        if len(self.buffer) >= self.buffer_size:
                            if self.on_buffer_full:
                                await self.on_buffer_full(self.buffer.copy())
                            self.buffer.clear()

                        if duration_seconds:
                            elapsed = time.perf_counter() - self.start_time
                            if elapsed >= duration_seconds:
                                print(f"[WS] Duration {duration_seconds}s reached, stopping.")
                                return

            except (websockets.ConnectionClosed, ConnectionError) as e:
                self._reconnect_count += 1
                wait = min(3 * self._reconnect_count, 30)
                print(f"[WS] Connection lost: {e}. Reconnecting in {wait}s...")
                await asyncio.sleep(wait)

            except Exception as e:
                print(f"[WS] Unexpected error: {e}")
                raise

    def get_stats(self) -> Dict:
        """Return ingestion throughput stats."""
        elapsed = time.perf_counter() - self.start_time if self.start_time else 0
        return {
            "total_received": self.total_received,
            "elapsed_seconds": round(elapsed, 2),
            "msgs_per_second": round(self.total_received / elapsed, 2) if elapsed > 0 else 0,
            "reconnect_count": self._reconnect_count
        }
