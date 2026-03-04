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


class PnLCalculator:

    def __init__(self):
        self.open_positions: List[Position] = []
        self.closed_trades: List[Dict] = []

    def open_position(
        self, symbol: str, side: str,
        entry_price: float, quantity: int,
        point_value: float = NQ_POINT_VALUE
    ):
        pos = Position(
            symbol=symbol, side=side,
            entry_price=entry_price, quantity=quantity,
            entry_time=datetime.utcnow(), point_value=point_value
        )
        self.open_positions.append(pos)
        print(f"[PnL] Opened {side} {quantity}x {symbol} @ {entry_price}")

    def close_position(self, index: int, exit_price: float) -> PnLResult:
        pos = self.open_positions.pop(index)
        result = self._calc_pnl(pos, exit_price)

        self.closed_trades.append({
            "symbol": pos.symbol, "side": pos.side,
            "entry_price": pos.entry_price, "exit_price": exit_price,
            "quantity": pos.quantity, "pnl": result.total_pnl,
            "entry_time": pos.entry_time, "exit_time": datetime.utcnow()
        })

        print(f"[PnL] Closed {pos.side} {pos.quantity}x {pos.symbol} "
              f"@ {exit_price} -> P&L: ${result.total_pnl:,.2f}")
        return result

    def _calc_pnl(self, pos: Position, current_price: float) -> PnLResult:
        if pos.side == "long":
            price_diff = current_price - pos.entry_price
        else:
            price_diff = pos.entry_price - current_price

        pnl = price_diff * pos.point_value * pos.quantity
        return PnLResult(
            unrealized_pnl=round(pnl, 2),
            realized_pnl=0.0,
            total_pnl=round(pnl, 2),
            pnl_per_contract=round(price_diff * pos.point_value, 2),
            return_pct=round((price_diff / pos.entry_price) * 100, 4)
        )

    def calculate(self, current_price: float) -> Dict:
        """Full portfolio P&L at current_price."""
        results = []
        total_unrealized = 0.0

        for pos in self.open_positions:
            r = self._calc_pnl(pos, current_price)
            total_unrealized += r.unrealized_pnl
            results.append({
                "symbol": pos.symbol, "side": pos.side,
                "entry_price": pos.entry_price, "quantity": pos.quantity,
                "unrealized_pnl": r.unrealized_pnl, "return_pct": r.return_pct
            })

        total_realized = sum(t["pnl"] for t in self.closed_trades)

        return {
            "positions": results,
            "total_unrealized": round(total_unrealized, 2),
            "total_realized": round(total_realized, 2),
            "total_pnl": round(total_unrealized + total_realized, 2)
        }


def calculate_pnl_series(
    entry_price: float,
    prices: np.ndarray,
    side: str = "long",
    quantity: int = 1,
    point_value: float = NQ_POINT_VALUE
) -> np.ndarray:
    """Vectorized P&L across a full price series."""
    if side not in ("long", "short"):
        raise ValueError(f"side must be 'long' or 'short', got '{side}'")

    if side == "long":
        return (prices - entry_price) * point_value * quantity
    else:
        return (entry_price - prices) * point_value * quantity
