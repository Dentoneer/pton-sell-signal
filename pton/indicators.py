"""Price indicators. All take a Series of closes and return a Series aligned to it."""
import numpy as np
import pandas as pd


def range_position(close: pd.Series, window: int = 120) -> pd.Series:
    """Where the close sits in its rolling [low, high] range: 0 = bottom, 1 = top, 0.5 if flat."""
    hi = close.rolling(window).max()
    lo = close.rolling(window).min()
    span = hi - lo
    pos = (close - lo) / span.where(span > 0)
    return pos.where(span > 0, 0.5).where(hi.notna())


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Wilder RSI. 100 when there were no losses, 50 when prices were flat."""
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    alpha = 1.0 / period
    avg_gain = gain.ewm(alpha=alpha, adjust=False, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=alpha, adjust=False, min_periods=period).mean()
    out = pd.Series(np.nan, index=close.index, dtype=float)
    valid = avg_gain.notna() & avg_loss.notna()
    both_zero = valid & (avg_gain == 0) & (avg_loss == 0)
    no_loss = valid & (avg_loss == 0) & ~both_zero
    normal = valid & (avg_loss > 0)
    rs = avg_gain[normal] / avg_loss[normal]
    out[normal] = 100 - 100 / (1 + rs)
    out[no_loss] = 100.0
    out[both_zero] = 50.0
    return out


def bollinger(close: pd.Series, period: int = 20, k: float = 2.0):
    """Return (mid, upper, lower) bands using population standard deviation."""
    mid = close.rolling(period).mean()
    sd = close.rolling(period).std(ddof=0)
    return mid, mid + k * sd, mid - k * sd


def percent_b(close: pd.Series, period: int = 20, k: float = 2.0) -> pd.Series:
    """Bollinger %B: 0 at the lower band, 1 at the upper band, 0.5 if the band has no width."""
    mid, upper, lower = bollinger(close, period, k)
    width = upper - lower
    pb = (close - lower) / width.where(width > 0)
    return pb.where(width > 0, 0.5).where(mid.notna())
