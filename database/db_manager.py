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
