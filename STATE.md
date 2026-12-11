# STATE

_Last updated: 2026-12-11_

## Status
- Signal library, backtest, build script, dashboard and CI workflow are written; 24 tests pass.
- Live build works against real data (2026-12-11: $5.63, HOLD, 46% of range, next earnings 2027-02-04).
- Live: https://dentoneer.github.io/pton-sell-signal/ (repo Dentoneer/pton-sell-signal, public). First CI refresh succeeded 2026-12-11. Listed in sites-hub.

## Recent decisions
- Approach A (range-top signal, tranches) chosen; no forecast line.
- Kept the original thresholds despite weak backtest; results are shown honestly on the page.
- Position/tax inputs stored in localStorage only, so the public page leaks nothing.

## Open threads / next steps
- Marco may place standing limit-sell orders at Morgan Stanley; candidate: add a "suggested limit prices" panel (80% of range, 6-mo high, analyst median) to the page.
- Optional: phone notification when verdict flips to SELL.
- Phone-width layout couldn't be confirmed in headless Chrome (min ~500px viewport); check on a real phone.
