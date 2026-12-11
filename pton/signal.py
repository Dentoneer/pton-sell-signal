"""Daily verdict (SELL / WATCH / HOLD) and the guard notes around it."""
import math

import numpy as np
import pandas as pd

from . import config as C
from .indicators import bollinger, percent_b, range_position, rsi


def verdict(range_pos: float, rsi_val: float, pct_b: float) -> str:
    if any(v is None or (isinstance(v, float) and math.isnan(v)) for v in (range_pos, rsi_val, pct_b)):
        return "HOLD"
    stretched = rsi_val >= C.RSI_OVERBOUGHT or pct_b >= C.PCT_B_HIGH
    if range_pos >= C.SELL_RANGE and stretched:
        return "SELL"
    if range_pos >= C.WATCH_RANGE or stretched:
        return "WATCH"
    return "HOLD"


def compute_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Add indicator and verdict columns to a frame with a 'close' column."""
    f = df.copy()
    c = f["close"].astype(float)
    f["hi120"] = c.rolling(C.RANGE_WINDOW).max()
    f["lo120"] = c.rolling(C.RANGE_WINDOW).min()
    f["range_pos"] = range_position(c, C.RANGE_WINDOW)
    f["rsi"] = rsi(c, C.RSI_PERIOD)
    f["bb_mid"], f["bb_upper"], f["bb_lower"] = bollinger(c, C.BB_PERIOD, C.BB_K)
    f["pct_b"] = percent_b(c, C.BB_PERIOD, C.BB_K)
    f["verdict"] = [verdict(a, b, d) for a, b, d in zip(f["range_pos"], f["rsi"], f["pct_b"])]
    return f


def guards(frame: pd.DataFrame, earnings_dates) -> dict:
    """Notes for the latest day: upcoming earnings, upward breakout, trailing-stop alert."""
    today = frame.index[-1]
    close = float(frame["close"].iloc[-1])

    upcoming = sorted(pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d)
                      for d in earnings_dates)
    upcoming = [d for d in upcoming if d.normalize() >= today.normalize()]
    days = None
    if upcoming:
        days = int(np.busday_count(today.date(), upcoming[0].date()))

    prior_high = frame["close"].iloc[:-1].tail(C.RANGE_WINDOW).max() if len(frame) > 1 else np.nan
    recent_high = float(frame["close"].tail(C.RANGE_WINDOW).max())
    drawdown = close / recent_high - 1 if recent_high > 0 else 0.0

    return {
        "earnings_soon": days is not None and 0 <= days <= C.EARNINGS_WARN_DAYS,
        "days_to_earnings": days,
        "next_earnings": upcoming[0].date().isoformat() if upcoming else None,
        "breakout": bool(len(frame) > C.RANGE_WINDOW and close > prior_high),
        "trailing_stop": bool(drawdown < -C.TRAILING_STOP),
        "drawdown_from_high": float(drawdown),
    }
