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


class RiskManager:

    def __init__(
        self,
        daily_loss_limit: float = RISK_DAILY_LOSS_LIMIT,
        max_drawdown_pct: float = RISK_MAX_DRAWDOWN_PCT
    ):
        self.daily_loss_limit = daily_loss_limit
        self.max_drawdown_pct = max_drawdown_pct

    def evaluate(self, daily_pnl: float, equity_curve: np.ndarray) -> RiskMetrics:
        remaining = self.daily_loss_limit - daily_pnl
        used_pct = (
            (daily_pnl / self.daily_loss_limit * 100)
            if self.daily_loss_limit != 0 else 0
        )

        dd, dd_pct = self._max_drawdown(equity_curve)

        limit_breached = (
            daily_pnl <= self.daily_loss_limit or
            dd_pct >= self.max_drawdown_pct
        )

        return RiskMetrics(
            daily_pnl=round(daily_pnl, 2),
            daily_loss_limit=self.daily_loss_limit,
            daily_loss_remaining=round(remaining, 2),
            daily_loss_used_pct=round(used_pct, 2),
            max_drawdown=round(dd, 2),
            max_drawdown_pct=round(dd_pct, 4),
            is_limit_breached=limit_breached,
            risk_level=self._assess_risk_level(used_pct, dd_pct)
        )

    def _max_drawdown(self, equity_curve: np.ndarray) -> tuple:
        """Max drawdown in dollars and as fraction of peak."""
        if len(equity_curve) < 2:
            return 0.0, 0.0

        peak = np.maximum.accumulate(equity_curve)
        drawdown = peak - equity_curve
        max_dd = np.max(drawdown)
        peak_at_max = peak[np.argmax(drawdown)]
        max_dd_pct = max_dd / peak_at_max if peak_at_max > 0 else 0

        return max_dd, max_dd_pct

    def _assess_risk_level(self, loss_used_pct: float, drawdown_pct: float) -> str:
        if loss_used_pct >= 90 or drawdown_pct >= self.max_drawdown_pct * 0.9:
            return "CRITICAL"
        elif loss_used_pct >= 75:
            return "HIGH"
        elif loss_used_pct >= 50:
            return "MEDIUM"
        else:
            return "LOW"


def position_concentration(positions: List[Dict]) -> Dict:
    """Fraction of total notional exposure per symbol.

    Args:
        positions: [{"symbol": "NQ", "notional": 360000}, ...]
    Returns:
        {"NQ": 0.8, "ES": 0.2}
    """
    if not positions:
        return {}
    total = sum(abs(p["notional"]) for p in positions)
    if total == 0:
        return {}
    return {p["symbol"]: round(abs(p["notional"]) / total, 4) for p in positions}
