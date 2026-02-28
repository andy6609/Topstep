"""
PostgreSQL table schemas.
"""

# raw trade data from Binance — one row per fill
CREATE_TRADES_TABLE = """
CREATE TABLE IF NOT EXISTS trades (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    price           DECIMAL(20, 8) NOT NULL,
    quantity        DECIMAL(20, 8) NOT NULL,
    timestamp       TIMESTAMP NOT NULL,
    is_buyer_maker  BOOLEAN NOT NULL
);
"""

# 1-minute OHLCV candles (aggregated from trades)
CREATE_OHLCV_1M_TABLE = """
CREATE TABLE IF NOT EXISTS ohlcv_1m (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    open            DECIMAL(20, 8) NOT NULL,
    high            DECIMAL(20, 8) NOT NULL,
    low             DECIMAL(20, 8) NOT NULL,
    close           DECIMAL(20, 8) NOT NULL,
    volume          DECIMAL(20, 8) NOT NULL,
    trade_count     INTEGER NOT NULL,
    timestamp       TIMESTAMP NOT NULL UNIQUE
);
"""

# 1-hour OHLCV candles (NQ historical from Yahoo Finance)
CREATE_OHLCV_1H_TABLE = """
CREATE TABLE IF NOT EXISTS ohlcv_1h (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    open            DECIMAL(20, 8) NOT NULL,
    high            DECIMAL(20, 8) NOT NULL,
    low             DECIMAL(20, 8) NOT NULL,
    close           DECIMAL(20, 8) NOT NULL,
    volume          DECIMAL(20, 8) NOT NULL,
    timestamp       TIMESTAMP NOT NULL UNIQUE
);
"""
