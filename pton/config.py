"""All tunable thresholds for the sell signal (see the design doc)."""

TICKER = "PTON"

RANGE_WINDOW = 120        # trading days used for the high/low range
RSI_PERIOD = 14
RSI_OVERBOUGHT = 70.0
BB_PERIOD = 20
BB_K = 2.0
PCT_B_HIGH = 1.0          # at/above the upper Bollinger band

SELL_RANGE = 0.80         # SELL needs range position >= this AND an overbought indicator
WATCH_RANGE = 0.70

EARNINGS_WARN_DAYS = 5    # trading days before earnings
TRAILING_STOP = 0.20      # alert when close is this far below the 120-day high

BT_WINDOW = 126           # ~6 months
BT_TRANCHES = 4
BT_MIN_GAP = 10           # trading days between tranche sales
BT_STEP = 21              # start a new window every ~month

OUTLOOK_DAYS = 126
OUTLOOK_PATHS = 20000
OUTLOOK_BLOCK = 10
OUTLOOK_LOOKBACK = 756
OUTLOOK_SEED = 42
