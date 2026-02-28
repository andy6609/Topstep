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

# computed analytics results (volatility, pnl, risk metrics)
CREATE_ANALYTICS_TABLE = """
CREATE TABLE IF NOT EXISTS analytics_results (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    metric_name     VARCHAR(50) NOT NULL,
    metric_value    DECIMAL(20, 8) NOT NULL,
    window_size     INTEGER,
    timestamp       TIMESTAMP NOT NULL
);
"""

# indexes for fast timestamp-based range queries
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);",
    "CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);",
    "CREATE INDEX IF NOT EXISTS idx_ohlcv_1m_timestamp ON ohlcv_1m(timestamp);",
    "CREATE INDEX IF NOT EXISTS idx_ohlcv_1h_timestamp ON ohlcv_1h(timestamp);",
    "CREATE INDEX IF NOT EXISTS idx_analytics_timestamp ON analytics_results(timestamp);",
    "CREATE INDEX IF NOT EXISTS idx_analytics_metric ON analytics_results(metric_name);",
]
