"""
Application constants
"""

# Market constants
INDIAN_INDICES = [
    "^NSEI",      # NIFTY 50
    "^BSESN",     # SENSEX
    "^NSEBANK",   # BANK NIFTY
    "^NSEMID",    # NIFTY MIDCAP
    "^NSESML",    # NIFTY SMALLCAP
]

US_INDICES = [
    "^DJI",       # Dow Jones
    "^GSPC",      # S&P 500
    "^IXIC",      # NASDAQ
    "^RUT",       # Russell 2000
]

# Timeframes
VALID_TIMEFRAMES = ["1m", "5m", "15m", "30m", "1h", "4h", "1d", "1w"]

# Trading constants
MAX_POSITION_SIZE_PERCENT = 10.0  # Maximum 10% of portfolio per trade
DEFAULT_STOP_LOSS_PERCENT = 2.0   # Default 2% stop loss
DEFAULT_TAKE_PROFIT_PERCENT = 6.0  # Default 6% take profit (3:1 R:R)

# Order block constants
ORDER_BLOCK_TYPES = ["bullish", "bearish"]
MIN_SIGNAL_STRENGTH = 0.6
MAX_SIGNAL_STRENGTH = 1.0

# Alert conditions
ALERT_CONDITIONS = ["above", "below", "crosses", "crosses_above", "crosses_below"]

# Market sentiment
MARKET_SENTIMENTS = ["BULLISH", "BEARISH", "NEUTRAL"]

# API rate limits
DEFAULT_RATE_LIMIT = "60/minute"
STRICT_RATE_LIMIT = "30/minute"

# Cache TTL (seconds)
QUOTE_CACHE_TTL = 60          # 1 minute
HISTORICAL_CACHE_TTL = 300    # 5 minutes
ORDER_BLOCK_CACHE_TTL = 3600  # 1 hour

# Notification types
NOTIFICATION_TYPES = {
    "ALERT": "alert",
    "ORDER_BLOCK": "order_block",
    "TRADE": "trade",
    "SYSTEM": "system"
}

# HTTP status messages
HTTP_MESSAGES = {
    200: "Success",
    201: "Created",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    422: "Validation Error",
    429: "Too Many Requests",
    500: "Internal Server Error"
}
