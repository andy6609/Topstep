"""
Risk management engine (Topstep Combine rules).
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Dict

from config import RISK_DAILY_LOSS_LIMIT, RISK_MAX_DRAWDOWN_PCT


@dataclass
class RiskMetrics:
    daily_pnl: float
    daily_loss_limit: float
    daily_loss_remaining: float
    daily_loss_used_pct: float
    max_drawdown: float
    max_drawdown_pct: float
    is_limit_breached: bool
    risk_level: str         # LOW / MEDIUM / HIGH / CRITICAL
