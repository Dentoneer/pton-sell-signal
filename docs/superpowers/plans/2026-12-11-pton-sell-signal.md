# PTON Sell Signal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Daily-refreshed static dashboard giving a SELL A CHUNK / WATCH / HOLD verdict for PTON, with a backtest and private tranche/tax tracking.

**Architecture:** Pure-Python signal library (`pton/`) computes indicators, verdict, guards and backtest from a price DataFrame; `build.py` fetches data with yfinance and writes `data/signal.json`; static `index.html` renders it. GitHub Actions refreshes weekdays after close; GitHub Pages hosts.

**Tech Stack:** Python 3.12 (CI) / 3.14 (local), pandas, numpy, yfinance, pytest; vanilla JS + Chart.js (CDN) in the page.

**Spec:** `docs/superpowers/specs/2026-12-11-pton-sell-signal-design.md`

## Global Constraints

- Range window 120 trading days; RSI(14) overbought ≥ 70; Bollinger 20-day, 2σ, %B ≥ 1.0.
- SELL: range position ≥ 0.80 AND (RSI ≥ 70 OR %B ≥ 1.0). WATCH: range ≥ 0.70 OR RSI ≥ 70 OR %B ≥ 1.0. Else HOLD.
- Earnings warning within 5 trading days before earnings. Breakout: close > prior 120-day high. Trailing-stop alert: close < 0.80 × 120-day high.
- Backtest: ~3 years, rolling 6-month (126 trading day) windows, 4 tranches on SELL days ≥ 10 trading days apart.
- All thresholds in `pton/config.py`.
- No position data (shares, basis, dates, tranches) in any committed file or in `signal.json`; browser localStorage only.
- No forecast line anywhere.

## Review Focus

- Fewer than 120 days of history → indicators are NaN; verdict must be HOLD, not crash.
- Flat prices (high == low, zero losses) → range position and RSI must not divide by zero.
- yfinance returns nothing / errors → keep last good `signal.json`, exit non-zero without overwriting.
- No upcoming earnings date known → no warning, field null.
- Backtest window with fewer than 4 SELL days → sells the remainder at window end (counted honestly).

---

### Task 1: Indicators (`pton/indicators.py`, `tests/test_indicators.py`)

- Produces: `range_position(close: pd.Series, window=120) -> pd.Series` (0..1, NaN until window full, 0.5 when flat); `rsi(close, period=14) -> pd.Series` (Wilder smoothing; 100 when no losses, 50 when flat); `percent_b(close, period=20, k=2.0) -> pd.Series` (0.5 when σ=0).
- Tests: known values on synthetic series; flat series; short series all NaN.

### Task 2: Verdict + guards (`pton/signal.py`, `tests/test_signal.py`)

- Produces: `verdict(range_pos, rsi, pct_b) -> str` in {"SELL","WATCH","HOLD"} (NaN → HOLD); `compute_frame(df) -> pd.DataFrame` adding columns `range_pos, rsi, pct_b, hi120, lo120, bb_upper, bb_lower, bb_mid, verdict`; `guards(frame, earnings_dates, today_idx) -> dict` with `earnings_soon: bool, days_to_earnings: int|None, breakout: bool, trailing_stop: bool, drawdown_from_high: float`.

### Task 3: Backtest (`pton/backtest.py`, `tests/test_backtest.py`)

- Produces: `backtest(frame, window=126, tranches=4, min_gap=10, step=21) -> dict` with `windows, avg_vs_random_pct, avg_capture_of_high_pct, signal_days_per_window, sell_days_total`.
- Random baseline = window mean close (expected value of a uniformly random sale day).

### Task 4: Build script (`build.py`)

- Fetch 4y daily history via yfinance, earnings dates, analyst targets; write `data/signal.json` (latest snapshot, guards, 1y chart series, past SELL days, backtest, targets, `as_of`). On fetch failure exit 1 without writing.

### Task 5: Dashboard (`index.html`) + CI (`.github/workflows/refresh.yml`) + primers

- Page per spec mockup; settings panel stores shares/basis/purchase date/tranches in localStorage; tax note (long-term after 365 days).
- Workflow: weekdays 21:30 UTC, runs tests then build, commits `data/signal.json`.
- `CLAUDE.md`, `STATE.md`, README, sites-hub entry.
