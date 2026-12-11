# STATE

_Last updated: 2026-12-11_

## Status
- Signal library, backtest, build script, dashboard and CI workflow are written; 24 tests pass.
- Live build works against real data (2026-12-11: $5.63, HOLD, 46% of range, next earnings 2027-02-04).
- Live: https://dentoneer.github.io/pton-sell-signal/ (repo Dentoneer/pton-sell-signal, public). First CI refresh succeeded 2026-12-11. Listed in sites-hub.
- 2026-12-11: Added 6-month block-bootstrap "likely range" cone (`pton/outlook.py`, p10–p90 / p25–p75 / p50) and 6-month ladder fill odds + dip odds to `build.py` and `index.html`.

## Recent decisions
- Approach A (range-top signal, tranches) chosen; no forecast line.
- Kept the original thresholds despite weak backtest; results are shown honestly on the page.
- Position/tax inputs stored in localStorage only, so the public page leaks nothing.

## Open threads / next steps
- Marco may place standing GTC limit-sell orders at Morgan Stanley at Work (shares never expire; GTC orders and options do). Check Peloton trading window / 10b5-1 first.
- Optional: phone notification when verdict flips to SELL.
- Phone-width layout couldn't be confirmed in headless Chrome (min ~500px viewport); check on a real phone.

## Handoff (2026-12-11, Claude usage critical)
- Marco's actual holdings (Morgan Stanley at Work): 9,448 PTON shares + 181 ESPP shares (~$54k at $5.62); 1,751 NQ + 1,200 ISO options underwater (keep, nothing to sell).
- He is/was a Peloton employee → trading windows/blackouts and pre-clearance may apply; must check before placing GTC limit orders.
- Suggested ladder given: ~2,400 sh each @ $6.25 / $6.60 / $7.00, rest @ $7.75 (GTC limit). He asked about a single $7 exit.
- DONE: "Suggested limit-sell prices" box (pton/ladder.py `suggest_ladder`, JSON key `ladder`): SELL-zone start, 6-mo high, analyst median, analyst mean; rounded to $0.05, ascending, ≥2% above close. Order sizes use the shares saved in localStorage.
- 2026-12-11: chart history extended to 18 months (CHART_DAYS=378) with holiday-season shading (Nov 20–Jan 5). Past holidays: 6 of 7 years PTON fell from Jan 5 to end of Feb (holiday-quarter earnings in early Feb).
