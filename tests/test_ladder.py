import pytest

from pton.ladder import suggest_ladder


def test_ladder_from_todays_numbers():
    rungs = suggest_ladder(5.63, 4.79, 6.61, 7.0, 7.76)
    assert [r["price"] for r in rungs] == [6.25, 6.6, 7.0, 7.75]
    assert rungs[0]["vs_close_pct"] == pytest.approx(11.0, abs=0.1)


def test_ladder_always_ascending_and_above_close():
    # price already at the top of the range and analysts below it
    rungs = suggest_ladder(6.60, 4.79, 6.61, 5.0, 5.5)
    prices = [r["price"] for r in rungs]
    assert prices == sorted(prices) and len(set(prices)) == 4
    assert prices[0] > 6.60


def test_ladder_without_analyst_targets():
    rungs = suggest_ladder(5.63, 4.79, 6.61, None, float("nan"))
    assert rungs[2]["price"] == 7.0 and "above the 6-month high" in rungs[2]["why"]
    assert rungs[3]["price"] == 7.75
