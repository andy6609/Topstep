"""
Volatility calculation engine.
"""

import numpy as np
import pandas as pd
from typing import Dict

from config import VOLATILITY_WINDOW


def realized_volatility(
    prices: np.ndarray,
    window: int = VOLATILITY_WINDOW,
    annualize: bool = True
) -> np.ndarray:
    """Rolling realized volatility via log returns.

    log_return = ln(P_t / P_{t-1})
    vol = rolling std of log_returns over `window` bars
    """
    log_returns = np.log(prices[1:] / prices[:-1])
    vol = pd.Series(log_returns).rolling(window=window).std().values

    if annualize:
        vol = vol * np.sqrt(252)

    # prepend NaN to match input length
    return np.concatenate([[np.nan], vol])


def realized_volatility_naive(
    prices: np.ndarray,
    window: int = VOLATILITY_WINDOW
) -> np.ndarray:
    """Same computation with a plain Python loop — for benchmark comparison only.

    Exists to demonstrate how much slower pure Python is vs NumPy.
    """
    n = len(prices)
    vol = np.full(n, np.nan)

    for i in range(window + 1, n):
        window_prices = prices[i - window:i + 1]
        log_rets = []
        for j in range(1, len(window_prices)):
            log_rets.append(np.log(window_prices[j] / window_prices[j - 1]))
        vol[i] = np.std(log_rets, ddof=1) * np.sqrt(252)

    return vol


def volatility_by_hour(df: pd.DataFrame) -> Dict[int, float]:
    """Average annualized volatility per hour of day.

    Useful for NQ: find which hours move the most.
    Args:
        df: DataFrame with 'timestamp' and 'close' columns
    Returns:
        {9: 0.15, 10: 0.22, ...}
    """
    df = df.copy()
    df["log_return"] = np.log(df["close"] / df["close"].shift(1))
    df["hour"] = pd.to_datetime(df["timestamp"], utc=True).dt.hour

    return (
        df.groupby("hour")["log_return"]
        .std()
        .apply(lambda x: x * np.sqrt(252))
        .to_dict()
    )
