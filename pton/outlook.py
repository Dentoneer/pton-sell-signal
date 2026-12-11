"""Six-month block-bootstrap price range ("likely range" cone) and limit-order fill odds."""
import math

import numpy as np
import pandas as pd

from . import config as C


def outlook(
    close: pd.Series,
    ladder_prices: list[float],
    days: int = C.OUTLOOK_DAYS,
    n: int = C.OUTLOOK_PATHS,
    block: int = C.OUTLOOK_BLOCK,
    lookback: int = C.OUTLOOK_LOOKBACK,
    seed: int = C.OUTLOOK_SEED,
) -> dict | None:
    """Replay historical daily log returns (de-meaned, in contiguous blocks) to estimate
    where price could plausibly land over the next `days` trading days and the chance each
    limit-sell price in `ladder_prices` is reached along the way."""
    c = close.dropna().astype(float).iloc[-lookback:]
    if len(c) < 2 or (c <= 0).any():
        return None
    r = np.diff(np.log(c.to_numpy(dtype=float)))
    if len(r) < 300 or len(r) < block:
        return None

    r = r - r.mean()
    annual_vol_pct = round(float(np.std(r) * math.sqrt(252) * 100), 1)

    n_blocks = math.ceil(days / block)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, len(r) - block + 1, size=(n, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n, n_blocks * block)[:, :days]
    paths_r = r[idx]

    start = float(c.iloc[-1])
    prices = start * np.exp(np.cumsum(paths_r, axis=1))

    keys = ("p10", "p25", "p50", "p75", "p90")
    pcts = np.percentile(prices, [10, 25, 50, 75, 90], axis=0)
    bands = {k: [round(float(v), 4) for v in row] for k, row in zip(keys, pcts)}
    end = {k: round(float(row[-1]), 2) for k, row in zip(keys, pcts)}

    path_max = prices.max(axis=1)
    fill_odds = [round(float(np.mean(path_max >= p) * 100), 1) for p in ladder_prices]

    dip_threshold = 0.82 * start
    path_min = prices.min(axis=1)
    dip_below_pct = round(float(np.mean(path_min <= dip_threshold) * 100), 1)

    next_bday = pd.Timestamp(close.index[-1]) + pd.offsets.BDay(1)
    dates = [d.date().isoformat() for d in pd.bdate_range(next_bday, periods=days)]

    return {
        "start": round(start, 4),
        "horizon_days": int(days),
        "annual_vol_pct": annual_vol_pct,
        "dates": dates,
        "bands": bands,
        "end": end,
        "fill_odds": fill_odds,
        "dip_below_pct": dip_below_pct,
        "dip_level": round(dip_threshold, 2),
    }
