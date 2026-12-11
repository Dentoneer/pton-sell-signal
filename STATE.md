# STATE

_Last updated: 2026-12-11_

## Status
- Live: https://dentoneer.github.io/pton-sell-signal/ (public repo). CI refreshes weekdays 21:30 UTC; listed in sites-hub. 31 tests pass.
- Page sections: verdict + indicators; chart (18 months history, holiday-season shading Nov 20–Jan 5, 6-month "likely range" cone with ladder price lines); suggested limit-sell prices with 6-month fill odds; private sell plan (localStorage); evidence/backtest; analyst context.
- 2026-12-11 snapshot: $5.47, HOLD, 37% of range; ladder $6.25 / $6.60 / $7.00 / $7.75 with fill odds ~72 / 64 / 56 / 43%; next earnings 2027-02-04.

## Recent decisions
- Approach A (range-top signal, tranches); the cone is labeled "not a forecast" (block bootstrap of de-meaned 3y returns, no assumed trend).
- Kept the original thresholds despite weak backtest; results shown honestly on the page.
- No personal or position data in this repo (it is public): not in code, JSON, or these notes. Position inputs live only in browser localStorage; personal context lives in Claude's local memory.
- Holiday finding (7 years, small sample): PTON often spikes 20%+ during Nov 20–Jan 5, and fell Jan 5 → end Feb in 6 of 7 years (holiday-quarter earnings in early Feb).

## Open threads / next steps
- Optional: phone notification when verdict flips to SELL or a ladder price is hit.
- Phone-width layout not confirmed (headless Chrome min ~500px); check on a real phone.
