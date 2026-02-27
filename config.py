"""
project-wide configuration.
"""

import os

# ── PostgreSQL ──
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "trading_pipeline",
    "user": os.environ.get("DB_USER", "idong-yun"),
    "password": os.environ.get("DB_PASSWORD", ""),
}
