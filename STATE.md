# STATE

_Last updated: 2026-12-11_

## Status
- Signal library, backtest, build script, dashboard and CI workflow are written; 24 tests pass.
- Live build works against real data (2026-12-11: $5.63, HOLD, 46% of range, next earnings 2027-02-04).
- Committed locally only. **Not yet on GitHub / Pages** — waiting on Marco's OK to create the repo and publish.

## Recent decisions
- Approach A (range-top signal, tranches) chosen; no forecast line.
- Kept the original thresholds despite weak backtest; results are shown honestly on the page.
- Position/tax inputs stored in localStorage only, so the public page leaks nothing.

## Open threads / next steps
- Create GitHub repo, push, enable Pages, add to sites-hub.
- Optional: phone notification when verdict flips to SELL.
- Phone-width layout couldn't be confirmed in headless Chrome (min ~500px viewport); check on a real phone.
