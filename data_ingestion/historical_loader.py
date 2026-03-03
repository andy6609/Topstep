"""
Yahoo Finance historical data loader for NQ=F.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime
from typing import List, Dict

from config import YAHOO_SYMBOL, YAHOO_PERIOD, YAHOO_INTERVAL


class HistoricalLoader:

    def __init__(
        self,
        symbol: str = YAHOO_SYMBOL,
        period: str = YAHOO_PERIOD,
        interval: str = YAHOO_INTERVAL
    ):
        self.symbol = symbol
        self.period = period
        self.interval = interval
        self.raw_df: pd.DataFrame = None

    def fetch(self) -> List[Dict]:
        """Download OHLCV from Yahoo Finance."""
        print(f"[Historical] Fetching {self.symbol} ({self.period}, {self.interval})...")

        ticker = yf.Ticker(self.symbol)
        df = ticker.history(period=self.period, interval=self.interval)

        # drop NaN rows (holidays, gaps in futures data)
        df = df.dropna()
        self.raw_df = df.copy()

        candles = []
        for idx, row in df.iterrows():
            # normalize to UTC naive datetime for consistent DB storage
            ts = idx
            if hasattr(ts, "tzinfo") and ts.tzinfo is not None:
                ts = ts.tz_convert("UTC").tz_localize(None)
            else:
                ts = ts.tz_localize(None) if hasattr(ts, "tz_localize") else ts

            candles.append({
                "symbol": self.symbol,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": float(row["Volume"]),
                "timestamp": ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts,
            })

        print(f"[Historical] Fetched {len(candles)} candles.")
        return candles

    def save_to_db(self, db_manager, table: str = "ohlcv_1h") -> float:
        """Fetch and insert into DB. Returns elapsed seconds."""
        candles = self.fetch()
        elapsed = db_manager.insert_ohlcv(table, candles)
        print(f"[Historical] Saved {len(candles)} candles in {elapsed:.3f}s")
        return elapsed

    def get_dataframe(self) -> pd.DataFrame:
        """Return cached DataFrame (fetches if needed)."""
        if self.raw_df is None:
            self.fetch()
        return self.raw_df
