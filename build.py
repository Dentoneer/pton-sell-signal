"""Fetch PTON data, compute the sell signal and backtest, write data/signal.json.

On any fetch failure, exits non-zero and leaves the last good signal.json untouched.
Never writes position data (shares, cost basis, dates) - that lives only in the browser.
"""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

from pton import config as C
from pton.backtest import backtest, followthrough
from pton.ladder import suggest_ladder
from pton.outlook import outlook
from pton.signal import compute_frame, guards

OUT = Path(__file__).parent / "data" / "signal.json"
CHART_DAYS = 378  # ~18 months


def _num(v, nd=4):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else round(f, nd)


def fetch(ticker: str):
    t = yf.Ticker(ticker)
    hist = t.history(period="4y", auto_adjust=True)
    if hist is None or hist.empty or len(hist) < C.RANGE_WINDOW + 20:
        raise RuntimeError(f"price history missing or too short ({0 if hist is None else len(hist)} rows)")
    df = pd.DataFrame({"close": hist["Close"].astype(float)})
    df.index = df.index.tz_localize(None).normalize()

    earnings = pd.DataFrame()
    try:
        ed = t.get_earnings_dates(limit=16)
        earnings = ed if ed is not None else pd.DataFrame()
    except Exception as e:  # non-fatal: signal still works without it
        print(f"warn: earnings dates unavailable: {e}", file=sys.stderr)
    targets = {}
    try:
        targets = t.analyst_price_targets or {}
    except Exception as e:
        print(f"warn: analyst targets unavailable: {e}", file=sys.stderr)
    return df, earnings, targets


def build(df: pd.DataFrame, earnings: pd.DataFrame, targets: dict) -> dict:
    f = compute_frame(df)
    earn_dates = []
    history = []
    if earnings is not None and not earnings.empty:
        idx = earnings.index.tz_localize(None) if earnings.index.tz is not None else earnings.index
        earn_dates = list(idx.normalize())
        col = lambda name: earnings[name] if name in earnings.columns else [None] * len(earnings)
        for d, est, rep, sur in zip(idx, col("EPS Estimate"), col("Reported EPS"), col("Surprise(%)")):
            if d.normalize() <= f.index[-1]:
                history.append({
                    "date": d.date().isoformat(),
                    "eps_estimate": _num(est),
                    "eps_reported": _num(rep),
                    "surprise_pct": _num(sur, 1),
                })

    last = f.iloc[-1]
    prev_close = float(f["close"].iloc[-2])
    chart = f.tail(CHART_DAYS)
    chart_start = chart.index[0]

    ladder_list = suggest_ladder(
        float(last["close"]), float(last["lo120"]), float(last["hi120"]),
        _num(targets.get("median"), 2), _num(targets.get("mean"), 2),
    )
    try:
        out = outlook(f["close"], [r["price"] for r in ladder_list])
    except Exception as e:
        print(f"warn: outlook unavailable: {e}", file=sys.stderr)
        out = None

    return {
        "ticker": C.TICKER,
        "as_of": f.index[-1].date().isoformat(),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "latest": {
            "close": _num(last["close"]),
            "change_pct": _num((last["close"] / prev_close - 1) * 100, 2),
            "range_pos": _num(last["range_pos"]),
            "rsi": _num(last["rsi"], 1),
            "pct_b": _num(last["pct_b"], 3),
            "hi120": _num(last["hi120"]),
            "lo120": _num(last["lo120"]),
            "verdict": last["verdict"],
        },
        "guards": guards(f, earn_dates),
        "chart": {
            "dates": [d.date().isoformat() for d in chart.index],
            "close": [_num(v) for v in chart["close"]],
            "hi120": [_num(v) for v in chart["hi120"]],
            "lo120": [_num(v) for v in chart["lo120"]],
            "bb_upper": [_num(v) for v in chart["bb_upper"]],
            "bb_lower": [_num(v) for v in chart["bb_lower"]],
            "verdict": list(chart["verdict"]),
            "earnings": [d.date().isoformat() for d in earn_dates if chart_start <= d <= f.index[-1]],
        },
        "backtest": backtest(f),
        "followthrough": followthrough(f.iloc[-1000:], 20),
        "targets": {k: _num(targets.get(k), 2) for k in ("low", "mean", "median", "high")},
        "ladder": ladder_list,
        "outlook": out,
        "earnings_history": history[:6],
        "thresholds": {
            "range_window": C.RANGE_WINDOW, "sell_range": C.SELL_RANGE, "watch_range": C.WATCH_RANGE,
            "rsi_overbought": C.RSI_OVERBOUGHT, "pct_b_high": C.PCT_B_HIGH,
            "earnings_warn_days": C.EARNINGS_WARN_DAYS, "trailing_stop": C.TRAILING_STOP,
            "tranches": C.BT_TRANCHES, "min_gap": C.BT_MIN_GAP,
        },
    }


def main() -> int:
    try:
        df, earnings, targets = fetch(C.TICKER)
        data = build(df, earnings, targets)
    except Exception as e:
        print(f"error: {e} - keeping previous {OUT.name}", file=sys.stderr)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    lt = data["latest"]
    print(f"{data['as_of']} {C.TICKER} ${lt['close']} -> {lt['verdict']} "
          f"(range {lt['range_pos']}, RSI {lt['rsi']}, %B {lt['pct_b']}); backtest {data['backtest']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
