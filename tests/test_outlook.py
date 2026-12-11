import numpy as np
import pandas as pd

from pton.outlook import outlook


def _random_walk(length: int = 800, seed: int = 7) -> pd.Series:
    rng = np.random.default_rng(seed)
    log_ret = rng.normal(0.0, 0.03, size=length - 1)
    prices = 5.0 * np.exp(np.concatenate(([0.0], np.cumsum(log_ret))))
    idx = pd.bdate_range("2022-01-03", periods=length)
    return pd.Series(prices, index=idx)


def test_outlook_deterministic():
    s = _random_walk()
    ladder = [float(s.iloc[-1]) * m for m in (1.05, 1.2, 1.5)]
    a = outlook(s, ladder, n=2000, seed=42)
    b = outlook(s, ladder, n=2000, seed=42)
    assert a == b


def test_outlook_bands_dates_and_fill_odds():
    s = _random_walk(800, seed=11)
    last = float(s.iloc[-1])
    days = 126
    ladder = [last * 1.05, last * 1.2, last * 1.5]
    res = outlook(s, ladder, days=days, n=2000, seed=42)

    assert res is not None
    assert res["horizon_days"] == days
    assert len(res["dates"]) == days
    assert pd.Timestamp(res["dates"][0]) > s.index[-1]

    bands = res["bands"]
    for key in ("p10", "p25", "p50", "p75", "p90"):
        assert len(bands[key]) == days

    for i in range(days):
        assert bands["p10"][i] <= bands["p25"][i] <= bands["p50"][i] <= bands["p75"][i] <= bands["p90"][i]

    odds = res["fill_odds"]
    assert len(odds) == len(ladder)
    assert all(0.0 <= o <= 100.0 for o in odds)
    assert odds[0] >= odds[1] >= odds[2]
    assert 0.0 <= res["dip_below_pct"] <= 100.0
    assert res["dip_level"] == round(0.82 * last, 2)


def test_outlook_flat_series():
    idx = pd.bdate_range("2022-01-03", periods=800)
    s = pd.Series([5.0] * 800, index=idx)
    res = outlook(s, [5.5], days=126, n=2000, seed=42)

    assert res is not None
    assert res["annual_vol_pct"] == 0
    assert res["fill_odds"] == [0.0]
    for key in ("p10", "p25", "p50", "p75", "p90"):
        assert all(v == 5.0 for v in res["bands"][key])
        assert res["end"][key] == 5.0


def test_outlook_too_short_returns_none():
    s = _random_walk(200)
    assert outlook(s, [6.0, 7.0], n=2000, seed=42) is None
