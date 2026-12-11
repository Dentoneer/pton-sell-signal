# PTON Sell Signal

A daily-refreshed dashboard that says **SELL A CHUNK / WATCH / HOLD** for Peloton (PTON), based on
where the price sits in its 6-month range plus RSI and Bollinger bands. It is built for exiting a
sideways stock near the top of its range, in 4 tranches.

- `python build.py` fetches data (yfinance) and writes `data/signal.json`
- open `index.html` via any static server (`python -m http.server`) to view
- `python -m pytest -q` runs the tests
- thresholds: `pton/config.py`

Your position (shares, cost basis, purchase date, tranches sold) is stored only in your browser's
localStorage. It is never committed or sent anywhere.

Decision support, not financial advice.
