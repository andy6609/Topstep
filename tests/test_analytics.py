"""
Tests for analytics modules.
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analytics.volatility import realized_volatility, realized_volatility_naive
from analytics.pnl import PnLCalculator, calculate_pnl_series
from analytics.risk import RiskManager, position_concentration


# ── volatility ──

def test_realized_volatility_shape():
    prices = np.random.uniform(18000, 19000, 100)
    vol = realized_volatility(prices)
    assert len(vol) == len(prices)


def test_realized_volatility_first_nan():
    prices = np.random.uniform(18000, 19000, 50)
    vol = realized_volatility(prices)
    assert np.isnan(vol[0])


def test_vectorized_vs_naive_close():
    """Vectorized and naive should produce near-identical results.

    naive always annualizes, so compare with annualize=True (default).
    """
    prices = np.random.uniform(18000, 19000, 200)
    vec = realized_volatility(prices, annualize=True)
    naive = realized_volatility_naive(prices)
    mask = ~(np.isnan(vec) | np.isnan(naive))
    np.testing.assert_allclose(vec[mask], naive[mask], rtol=1e-5)


# ── pnl ──

def test_long_pnl_positive():
    calc = PnLCalculator()
    calc.open_position("NQ", "long", 18000, 1)
    result = calc.calculate(18100)
    assert result["total_unrealized"] == 2000.0  # 100 pts * $20


def test_short_pnl_positive():
    calc = PnLCalculator()
    calc.open_position("NQ", "short", 18000, 1)
    result = calc.calculate(17900)
    assert result["total_unrealized"] == 2000.0


def test_pnl_series_length():
    prices = np.array([18000.0, 18010.0, 18020.0])
    pnl = calculate_pnl_series(18000.0, prices)
    assert len(pnl) == 3


def test_pnl_series_values():
    prices = np.array([18000.0, 18050.0])
    pnl = calculate_pnl_series(18000.0, prices, side="long", quantity=2)
    assert pnl[0] == 0.0
    assert pnl[1] == 2000.0  # 50 pts * $20 * 2 contracts


# ── risk ──

def test_risk_low():
    rm = RiskManager()
    equity = np.array([50000.0, 50200.0])
    m = rm.evaluate(200, equity)
    assert m.risk_level == "LOW"
    assert not m.is_limit_breached


def test_risk_critical():
    rm = RiskManager()
    equity = np.array([50000.0, 47000.0])
    m = rm.evaluate(-2001, equity)
    assert m.is_limit_breached


def test_position_concentration():
    positions = [
        {"symbol": "NQ", "notional": 360000},
        {"symbol": "ES", "notional": 90000},
    ]
    conc = position_concentration(positions)
    assert conc["NQ"] == 0.8
    assert conc["ES"] == 0.2


def test_position_concentration_empty():
    assert position_concentration([]) == {}
