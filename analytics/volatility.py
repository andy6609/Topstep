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
