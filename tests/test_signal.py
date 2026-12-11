import math

import numpy as np
import pandas as pd
import pytest

from pton.signal import compute_frame, guards, verdict


@pytest.mark.parametrize(
    "rp, r, pb, expected",
    [
        (0.85, 72, 0.5, "SELL"),
        (0.85, 50, 1.05, "SELL"),
        (0.85, 50, 0.9, "WATCH"),
        (0.72, 40, 0.5, "WATCH"),
        (0.30, 71, 0.5, "WATCH"),
        (0.30, 50, 1.0, "WATCH"),
        (0.50, 50, 0.5, "HOLD"),
        (0.80, 70, 0.5, "SELL"),  # thresholds are inclusive
        (math.nan, 80, 1.2, "HOLD"),  # not enough history
    ],
)
def test_verdict(rp, r, pb, expected):
    assert verdict(rp, r, pb) == expected


def _frame(closes):
    idx = pd.bdate_range("2024-01-01", periods=len(closes))
    return pd.DataFrame({"close": closes}, index=idx)


def test_compute_frame_columns_and_short_history_holds():
    f = compute_frame(_frame(list(np.linspace(10, 12, 50))))
    for col in ["range_pos", "rsi", "pct_b", "hi120", "lo120", "bb_upper", "bb_lower", "bb_mid", "verdict"]:
        assert col in f.columns
    assert (f["verdict"] == "HOLD").all()


def test_guards_earnings_and_breakout_and_stop():
    closes = [10.0] * 130 + [12.0]
    f = compute_frame(_frame(closes))
    today = f.index[-1]
    earn = [today + pd.offsets.BDay(3)]
    g = guards(f, earn)
    assert g["earnings_soon"] is True
    assert g["days_to_earnings"] == 3
    assert g["breakout"] is True
    assert g["trailing_stop"] is False

    closes2 = [10.0] * 130 + [7.5]
    g2 = guards(compute_frame(_frame(closes2)), [])
    assert g2["trailing_stop"] is True
    assert g2["drawdown_from_high"] == pytest.approx(-0.25)
    assert g2["days_to_earnings"] is None
    assert g2["earnings_soon"] is False


def test_guards_far_earnings_not_flagged():
    f = compute_frame(_frame([10.0] * 130))
    g = guards(f, [f.index[-1] + pd.offsets.BDay(20)])
    assert g["earnings_soon"] is False
    assert g["days_to_earnings"] == 20
