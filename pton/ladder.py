"""Suggested limit-sell prices for a 4-order ladder, recomputed daily."""
import math

from . import config as C


def _ok(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v)) and v > 0


def _round5(v: float) -> float:
    return round(math.floor(v * 20 + 0.5) / 20, 2)  # nearest $0.05


def suggest_ladder(close: float, lo: float, hi: float, target_median=None, target_mean=None) -> list[dict]:
    """Four ascending limit prices, all above today's close:
    1) start of the SELL zone, 2) the 6-month high, 3) analyst median, 4) analyst mean.
    Missing analyst targets fall back to 6% / 17% above the 6-month high."""
    rungs = [
        (lo + C.SELL_RANGE * (hi - lo), "Start of the SELL zone (top 20% of the 6-month range)"),
        (hi, "6-month high"),
        (target_median if _ok(target_median) else hi * 1.06,
         "Analysts' median target" if _ok(target_median) else "6% above the 6-month high"),
        (target_mean if _ok(target_mean) else hi * 1.17,
         "Analysts' average target" if _ok(target_mean) else "17% above the 6-month high"),
    ]
    floor = close * 1.02  # a limit order at/below today's price would just sell now
    out, prev = [], 0.0
    for price, why in rungs:
        p = _round5(max(price, floor, prev + 0.05))
        if p <= prev:
            p = round(prev + 0.05, 2)
        out.append({"price": p, "why": why, "vs_close_pct": round((p / close - 1) * 100, 1)})
        prev = p
    return out
