import numpy as np
import pandas as pd
import pytest

from pton.backtest import backtest
from pton.signal import compute_frame


def _frame(closes):
    idx = pd.bdate_range("2022-01-01", periods=len(closes))
    return compute_frame(pd.DataFrame({"close": closes}, index=idx))


def test_backtest_on_oscillating_range_beats_random():
    t = np.arange(800)
    closes = 10 + 2 * np.sin(2 * np.pi * t / 60)  # clean sideways range
    res = backtest(_frame(closes))
    assert res["windows"] > 0
    assert res["avg_vs_random_pct"] > 5
    assert 0 < res["avg_capture_of_high_pct"] <= 100


def test_backtest_without_signals_sells_at_window_end():
    closes = np.linspace(20, 10, 600)  # steady decline: never a SELL
    res = backtest(_frame(closes))
    assert res["sell_days_total"] == 0
    # selling everything at the window end in a decline is worse than random
    assert res["avg_vs_random_pct"] < 0


def test_backtest_too_short_returns_empty():
    res = backtest(_frame([10.0] * 100))
    assert res["windows"] == 0
    assert res["avg_vs_random_pct"] is None


def test_followthrough_on_oscillation_sell_days_fall():
    from pton.backtest import followthrough
    t = np.arange(800)
    res = followthrough(_frame(10 + 2 * np.sin(2 * np.pi * t / 60)), horizon=20)
    assert res["n"] > 0
    assert res["median_pct"] < 0
    assert res["pct_fell"] > 50


def test_followthrough_no_signals():
    from pton.backtest import followthrough
    res = followthrough(_frame(np.linspace(20, 10, 600)))
    assert res["n"] == 0 and res["mean_pct"] is None
