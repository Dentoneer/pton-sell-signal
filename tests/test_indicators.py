import numpy as np
import pandas as pd
import pytest

from pton.indicators import percent_b, range_position, rsi


def test_range_position_top_bottom_and_mid():
    close = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    rp = range_position(close, window=5)
    assert rp.iloc[:4].isna().all()
    assert rp.iloc[4] == pytest.approx(1.0)
    rp2 = range_position(pd.Series([5.0, 4, 3, 2, 1]), window=5)
    assert rp2.iloc[4] == pytest.approx(0.0)
    rp3 = range_position(pd.Series([1.0, 5, 3, 3, 3]), window=5)
    assert rp3.iloc[4] == pytest.approx(0.5)


def test_range_position_flat_is_half():
    rp = range_position(pd.Series([2.0] * 10), window=5)
    assert rp.iloc[-1] == pytest.approx(0.5)


def test_rsi_all_gains_is_100_and_flat_is_50():
    up = rsi(pd.Series(np.arange(1, 40, dtype=float)), period=14)
    assert up.iloc[-1] == pytest.approx(100.0)
    flat = rsi(pd.Series([3.0] * 40), period=14)
    assert flat.iloc[-1] == pytest.approx(50.0)


def test_rsi_all_losses_is_0_and_bounded():
    down = rsi(pd.Series(np.arange(40, 1, -1, dtype=float)), period=14)
    assert down.iloc[-1] == pytest.approx(0.0)
    rng = np.random.default_rng(0)
    noisy = rsi(pd.Series(100 + rng.normal(0, 1, 300).cumsum()), period=14).dropna()
    assert noisy.between(0, 100).all()


def test_rsi_nan_before_period():
    r = rsi(pd.Series(np.arange(1, 40, dtype=float)), period=14)
    assert r.iloc[:14].isna().all()
    assert not np.isnan(r.iloc[14])


def test_percent_b_known_value_and_flat():
    close = pd.Series([1.0, 2, 3, 4, 5])
    pb = percent_b(close, period=5, k=2.0)
    mid, sd = 3.0, close.std(ddof=0)
    expected = (5 - (mid - 2 * sd)) / (4 * sd)
    assert pb.iloc[-1] == pytest.approx(expected)
    assert percent_b(pd.Series([4.0] * 10), period=5).iloc[-1] == pytest.approx(0.5)


def test_short_series_all_nan():
    s = pd.Series([1.0, 2.0, 3.0])
    assert range_position(s, 120).isna().all()
    assert rsi(s, 14).isna().all()
    assert percent_b(s, 20).isna().all()
