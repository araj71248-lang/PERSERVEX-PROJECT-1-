"""Signal generation for the Perservex dual-SMA strategy."""
from __future__ import annotations
import numpy as np
import pandas as pd


def add_signals(prices: pd.DataFrame, short_window: int = 10, long_window: int = 30) -> pd.DataFrame:
    """Calculate SMA crossovers; Target is the desired long/cash state at close t."""
    if not (1 <= int(short_window) < int(long_window)):
        raise ValueError("Require 1 <= short_window < long_window.")
    if "Close" not in prices.columns:
        raise ValueError("Input data must contain a Close column.")
    out = prices.copy().sort_index()
    close = pd.to_numeric(out["Close"], errors="coerce")
    out["Close"] = close
    out["SMA_Short"] = close.rolling(int(short_window), min_periods=int(short_window)).mean()
    out["SMA_Long"] = close.rolling(int(long_window), min_periods=int(long_window)).mean()
    valid = out["SMA_Short"].notna() & out["SMA_Long"].notna()
    above = (out["SMA_Short"] > out["SMA_Long"]) & valid
    prev_above = above.shift(1, fill_value=False)
    cross_up = above & ~prev_above
    cross_down = (~above) & prev_above & valid
    out["Signal"] = np.select([cross_up, cross_down], [1, -1], default=0).astype(int)
    state, holding = [], 0
    for sig in out["Signal"].to_numpy():
        if sig == 1: holding = 1
        elif sig == -1: holding = 0
        state.append(holding)
    out["Target"] = state
    return out
