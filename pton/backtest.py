"""How would the SELL rule have done versus selling on a random day?"""
import numpy as np
import pandas as pd

from . import config as C


def backtest(frame: pd.DataFrame, window: int = C.BT_WINDOW, tranches: int = C.BT_TRANCHES,
             min_gap: int = C.BT_MIN_GAP, step: int = C.BT_STEP) -> dict:
    """Roll `window`-day windows across the history (once indicators are valid). In each window,
    sell one tranche on each SELL day (at least `min_gap` days apart), up to `tranches`; any
    tranches left are sold at the window's last close. Random baseline = window mean close."""
    valid = frame["range_pos"].notna().to_numpy()
    if not valid.any():
        return _empty()
    first = int(np.argmax(valid))
    close = frame["close"].to_numpy(dtype=float)
    sell = (frame["verdict"] == "SELL").to_numpy()

    vs_random, capture, fired, total = [], [], [], 0
    for start in range(first, len(frame) - window + 1, step):
        end = start + window
        prices, last = [], -min_gap
        days_fired = 0
        for i in range(start, end):
            if sell[i]:
                days_fired += 1
                if len(prices) < tranches and i - last >= min_gap:
                    prices.append(close[i])
                    last = i
        total += len(prices)
        prices += [close[end - 1]] * (tranches - len(prices))
        avg = float(np.mean(prices))
        w = close[start:end]
        vs_random.append((avg / w.mean() - 1) * 100)
        capture.append(avg / w.max() * 100)
        fired.append(days_fired)

    if not vs_random:
        return _empty()
    return {
        "windows": len(vs_random),
        "avg_vs_random_pct": round(float(np.mean(vs_random)), 2),
        "pct_windows_beating_random": round(float(np.mean([v > 0 for v in vs_random]) * 100), 1),
        "avg_capture_of_high_pct": round(float(np.mean(capture)), 2),
        "signal_days_per_window": round(float(np.mean(fired)), 1),
        "sell_days_total": int(total),
    }


def _empty() -> dict:
    return {"windows": 0, "avg_vs_random_pct": None, "pct_windows_beating_random": None,
            "avg_capture_of_high_pct": None, "signal_days_per_window": None, "sell_days_total": 0}


def followthrough(frame: pd.DataFrame, horizon: int = 20) -> dict:
    """What the price did `horizon` days after past SELL days vs. after any day.
    A good sell signal is followed by drops (negative returns, high pct_fell)."""
    c = frame["close"].astype(float)
    fwd = c.shift(-horizon) / c - 1
    ok = fwd.notna() & frame["range_pos"].notna()
    sig = ok & (frame["verdict"] == "SELL")
    if not sig.any():
        return {"horizon": horizon, "n": 0, "mean_pct": None, "median_pct": None,
                "pct_fell": None, "all_days_mean_pct": _r(fwd[ok].mean() * 100) if ok.any() else None}
    s = fwd[sig]
    return {"horizon": horizon, "n": int(sig.sum()), "mean_pct": _r(s.mean() * 100),
            "median_pct": _r(s.median() * 100), "pct_fell": _r((s < 0).mean() * 100),
            "all_days_mean_pct": _r(fwd[ok].mean() * 100)}


def _r(v):
    return round(float(v), 1)
