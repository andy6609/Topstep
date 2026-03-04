"""
P&L calculation engine.

NQ contract spec: 1 point = $20, 1 tick = 0.25 points = $5
"""

import numpy as np
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional


NQ_TICK_SIZE = 0.25
NQ_TICK_VALUE = 5.0
NQ_POINT_VALUE = 20.0


@dataclass
class Position:
    symbol: str
    side: str               # "long" or "short"
    entry_price: float
    quantity: int
    entry_time: datetime
    point_value: float = NQ_POINT_VALUE


@dataclass
class PnLResult:
    unrealized_pnl: float
    realized_pnl: float
    total_pnl: float
    pnl_per_contract: float
    return_pct: float
