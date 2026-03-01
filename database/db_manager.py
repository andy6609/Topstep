"""
PostgreSQL connection management and CRUD.
"""

import psycopg2
from psycopg2 import pool, extras
from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Any, Optional
import time

from config import DB_CONFIG
from database.models import (
    CREATE_TRADES_TABLE, CREATE_OHLCV_1M_TABLE,
    CREATE_OHLCV_1H_TABLE, CREATE_ANALYTICS_TABLE,
    CREATE_INDEXES
)


class DatabaseManager:

    def __init__(self):
        self.pool = pool.ThreadedConnectionPool(
            minconn=2,
            maxconn=10,
            **DB_CONFIG
        )

    @contextmanager
    def get_connection(self):
        conn = self.pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.putconn(conn)

    def initialize(self):
        """Create all tables and indexes. Call once on first run."""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(CREATE_TRADES_TABLE)
                cur.execute(CREATE_OHLCV_1M_TABLE)
                cur.execute(CREATE_OHLCV_1H_TABLE)
                cur.execute(CREATE_ANALYTICS_TABLE)
                for idx_sql in CREATE_INDEXES:
                    cur.execute(idx_sql)
        print("[DB] Tables and indexes created.")

    def insert_trades(self, trades: List[Dict[str, Any]]) -> float:
        """Batch insert trade records. Returns elapsed seconds."""
        start = time.perf_counter()

        with self.get_connection() as conn:
            with conn.cursor() as cur:
                values = [
                    (t["symbol"], t["price"], t["quantity"],
                     t["timestamp"], t["is_buyer_maker"])
                    for t in trades
                ]
                extras.execute_values(
                    cur,
                    """INSERT INTO trades
                       (symbol, price, quantity, timestamp, is_buyer_maker)
                       VALUES %s""",
                    values
                )

        return time.perf_counter() - start

    def insert_ohlcv(self, table: str, candles: List[Dict]) -> float:
        """Batch insert OHLCV candles. ON CONFLICT DO NOTHING prevents duplicates."""
        start = time.perf_counter()

        with self.get_connection() as conn:
            with conn.cursor() as cur:
                if table == "ohlcv_1m":
                    values = [
                        (c["symbol"], c["open"], c["high"], c["low"],
                         c["close"], c["volume"], c["trade_count"], c["timestamp"])
                        for c in candles
                    ]
                    extras.execute_values(
                        cur,
                        f"""INSERT INTO {table}
                            (symbol, open, high, low, close, volume, trade_count, timestamp)
                            VALUES %s ON CONFLICT (timestamp) DO NOTHING""",
                        values
                    )
                else:  # ohlcv_1h
                    values = [
                        (c["symbol"], c["open"], c["high"], c["low"],
                         c["close"], c["volume"], c["timestamp"])
                        for c in candles
                    ]
                    extras.execute_values(
                        cur,
                        f"""INSERT INTO {table}
                            (symbol, open, high, low, close, volume, timestamp)
                            VALUES %s ON CONFLICT (timestamp) DO NOTHING""",
                        values
                    )

        return time.perf_counter() - start

    def query_ohlcv(
        self, table: str, symbol: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 1000
    ) -> List[Dict]:
        """Query OHLCV by time range. Fast because of timestamp index."""
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
                query = f"SELECT * FROM {table} WHERE symbol = %s"
                params = [symbol]

                if start_time:
                    query += " AND timestamp >= %s"
                    params.append(start_time)
                if end_time:
                    query += " AND timestamp <= %s"
                    params.append(end_time)

                query += " ORDER BY timestamp DESC LIMIT %s"
                params.append(limit)

                cur.execute(query, params)
                return [dict(row) for row in cur.fetchall()]

    def query_with_benchmark(self, query: str, params: list = None) -> Dict:
        """Run query and return rows plus elapsed ms."""
        start = time.perf_counter()

        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
                cur.execute(query, params or [])
                rows = [dict(r) for r in cur.fetchall()]

        elapsed_ms = (time.perf_counter() - start) * 1000
        return {
            "rows": rows,
            "elapsed_ms": round(elapsed_ms, 3),
            "row_count": len(rows)
        }

    def close(self):
        self.pool.closeall()
        print("[DB] All connections closed.")
