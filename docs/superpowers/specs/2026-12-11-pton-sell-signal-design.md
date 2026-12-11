# PTON Sell Signal — Design

_2026-12-11_

## Intent

The owner holds a Peloton (PTON) position and has no deadline to sell. The stock has been moving
sideways, and he wants to exit near the **top of its trading range** rather than at a random
point. He asked for a dashboard that gives a simple, data-based "sell now / wait" recommendation.

## Goals

- A daily-updated, one-page dashboard answering: **"Is today a good day to sell a chunk of PTON?"**
- Show *why*: where today's price sits in its range, and which indicators agree.
- A sell plan in chunks (default 4 tranches of ~25%), tracking which tranches are done.
- A backtest proving (or disproving) that the rule beats selling on a random day, using PTON's
  own history.
- Tax context next to every signal: gain/loss per share vs. cost basis, short- vs long-term
  status, and days until long-term if close.

## Non-goals

- Predicting future prices or "the exact top". No forecast line.
- Trading automatically. The dashboard recommends; the owner places orders themselves.
- Covering other tickers (the code may be generic, but the UI is PTON-only).

## Anti-goals (failure even if it "works")

- False precision: anything that looks like a prediction ("PTON will hit $X by March").
- Exposing the owner's position (share count, cost basis, dollar amount) on a public page.
- A signal that fires so often or so rarely that it's useless (checked by the backtest).

## Approaches considered

| | Approach | Trade-off | Decision |
|---|---|---|---|
| A | **Range-top signal**: rolling range position + RSI + Bollinger bands, sell in tranches, backtested | Honest, testable, fits a sideways stock; won't catch a breakout perfectly | **Chosen** |
| B | Earnings/letter-driven: sell into earnings pops, score shareholder-letter tone | Earnings moves are two-sided; text sentiment is noisy | Folded into A as *warnings* only |
| C | Price-forecast model (ARIMA/ML) | Confident-looking but no more accurate; invites over-trust | Rejected |

## The signal (approach A)

Computed daily from adjusted daily closes:

1. **Range position** — where today's close sits between the 120-trading-day low and high
   (0% = bottom, 100% = top).
2. **RSI(14)** — overbought when ≥ 70.
3. **Bollinger %B (20-day, 2σ)** — at/above the upper band when ≥ 1.0.

**Verdict** (shown as a big badge):
- **SELL A CHUNK** — range position ≥ 80% **and** at least one of RSI ≥ 70 or %B ≥ 1.0.
- **WATCH** — range position ≥ 70% or either indicator in its top zone alone.
- **HOLD** — otherwise.

**Guards:**
- **Earnings warning** — within 5 trading days before an earnings date, show a caution note
  (price may jump either way; selling a chunk before is a reasonable hedge).
- **Breakout note** — if the close is above the prior 120-day high, say the range may be
  breaking upward; suggest waiting for RSI to cool before selling more, but don't block.
- **Breakdown safety net** — if the close falls >20% below the most recent 120-day high,
  show a trailing-stop alert, so a slow slide doesn't strand the remaining shares.

Thresholds live in one config file so they can be tuned after looking at the backtest.

## Backtest

Over the last ~3 years of PTON data:
- Simulate selling 4 equal tranches on the first 4 distinct "SELL A CHUNK" days (≥ 10 trading
  days apart) within rolling 6-month windows.
- Compare the average sale price against (a) selling all on a random day in the same window and
  (b) the window's actual high.
- Show: % better than random, % of the window high captured, and how often the signal fired.

This is shown on the dashboard so the rule's track record is visible, not assumed.

## Dashboard contents

```
┌──────────────────────────────────────────────────────────┐
│  PTON  $X.XX  (+0.0%)          [  WATCH  ]               │
│  Range position: 74% of 120-day range                    │
│  RSI 64 · %B 0.88 · Earnings in 9 trading days           │
├──────────────────────────────────────────────────────────┤
│  Price chart, 1y: range band shaded, Bollinger bands,    │
│  past SELL days marked, earnings dates marked            │
├──────────────────────────────────────────────────────────┤
│  Your plan: [■][■][□][□]  2 of 4 tranches sold           │
│  Gain/loss vs. basis · short/long-term · tax note        │
├──────────────────────────────────────────────────────────┤
│  Backtest: rule beat random by N% · captured N% of high  │
│  Context: analyst target range · next earnings date      │
└──────────────────────────────────────────────────────────┘
```

Context panel: analyst mean/low/high price targets and next earnings date (from the data source;
shown as context only, not fed into the verdict).

## Architecture (builder's call, following the owner's existing dashboards)

- **Repo:** `Documents\github\pton-sell-signal` (new), with `CLAUDE.md` + `STATE.md` primer.
- **Data job:** Python script fetches daily OHLC, earnings dates, and analyst targets
  (via `yfinance`), computes indicators, verdict, and backtest, writes `data/signal.json`.
- **Refresh:** GitHub Actions on weekdays after market close (~4:30 PM ET), committing the new
  JSON — same pattern as Paddleboard.
- **Page:** a single static `index.html` (no build step) reading `data/signal.json`, hosted on
  GitHub Pages; charts with a lightweight library.
- **Privacy:** position data (shares, cost basis, purchase date, tranches sold) is entered on
  the page and stored **only in the browser's localStorage** — never committed, never in the
  JSON. The public page shows only PTON market data and the generic signal.
- **Tests:** unit tests for indicators, verdict rules, and backtest math on fixed sample data.
- Add the project to sites-hub.

## Left to the builder

- Chart library choice, exact styling.
- Handling of `yfinance` gaps/failures (keep the last good JSON; show "data as of" date).
- Optional later: a phone notification when the verdict flips to SELL A CHUNK.
