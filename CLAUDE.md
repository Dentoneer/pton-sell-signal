# pton-sell-signal — primer

**Purpose:** Marco holds ~$40k of PTON, doesn't need the cash, and wants to exit a sideways stock near
the top of its trading range. The dashboard gives a daily SELL A CHUNK / WATCH / HOLD verdict and a
4-tranche sell plan. Explicitly *not* a price forecaster (Marco agreed to approach A in the design doc).

**Architecture**
- `pton/indicators.py` range position (120d), Wilder RSI(14), Bollinger %B(20, 2σ)
- `pton/signal.py` `verdict()`, `compute_frame()`, `guards()` (earnings ≤5 trading days, breakout, 20% trailing stop)
- `pton/backtest.py` `backtest()` (rolling 126-day windows vs random-day baseline) and `followthrough()` (20-day forward returns after SELL days)
- `pton/ladder.py` `suggest_ladder()` daily 4-order limit-price ladder
- `pton/outlook.py` `outlook()` 6-month block-bootstrap "likely range" cone and limit-order fill odds
- `pton/config.py` every threshold
- `build.py` yfinance → `data/signal.json` (exits 1 and keeps old JSON on fetch failure)
- `index.html` static page, hand-drawn SVG chart, no build step, no CDN
- `.github/workflows/refresh.yml` weekdays 21:30 UTC: tests → build → commit JSON

**Conventions / key facts**
- Position data lives only in browser localStorage (`pton-plan-v1`). Never put it in the repo — the page is meant for public GitHub Pages.
- Rule: SELL = range ≥ 0.80 AND (RSI ≥ 70 OR %B ≥ 1.0); WATCH = range ≥ 0.70 OR either indicator stretched.
- Evidence (2026-12-11): on 4y of PTON, the rule is ~coin-flip (backtest −0.6% vs random; median 20d move after SELL −2.2% but mean +5.1% due to rallies). A "rollover" variant was tested and was no better; deliberately not tuned further to avoid overfitting. The page states this plainly.
- Local venv: `.venv` (Python 3.14). CI uses 3.12.
- Spec: `docs/superpowers/specs/2026-12-11-pton-sell-signal-design.md`; plan: `docs/superpowers/plans/`.
