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
