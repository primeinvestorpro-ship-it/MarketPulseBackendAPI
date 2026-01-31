"""
Helper utility functions
"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import hashlib
import secrets


def generate_token(length: int = 32) -> str:
    """Generate a secure random token"""
    return secrets.token_urlsafe(length)


def hash_string(text: str) -> str:
    """Hash a string using SHA-256"""
    return hashlib.sha256(text.encode()).hexdigest()


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency string"""
    symbol = "$" if currency == "USD" else "₹" if currency == "INR" else ""
    return f"{symbol}{amount:,.2f}"


def calculate_risk_reward_ratio(
    entry_price: float,
    stop_loss: float,
    take_profit: float
) -> float:
    """Calculate risk/reward ratio"""
    risk = abs(entry_price - stop_loss)
    reward = abs(take_profit - entry_price)
    
    if risk == 0:
        return 0.0
    
    return reward / risk


def calculate_position_size(
    account_balance: float,
    risk_percent: float,
    entry_price: float,
    stop_loss: float
) -> int:
    """
    Calculate position size based on risk management
    
    Args:
        account_balance: Total account balance
        risk_percent: Percentage of account to risk (e.g., 2.0 for 2%)
        entry_price: Entry price per share
        stop_loss: Stop loss price per share
    
    Returns:
        Number of shares to buy
    """
    risk_amount = account_balance * (risk_percent / 100)
    risk_per_share = abs(entry_price - stop_loss)
    
    if risk_per_share == 0:
        return 0
    
    position_size = int(risk_amount / risk_per_share)
    return position_size


def is_market_open(timezone: str = "Asia/Kolkata") -> bool:
    """
    Check if market is currently open
    
    Note: This is a simplified version. In production, you'd want to
    check actual market hours and holidays.
    """
    now = datetime.now()
    
    # Check if weekend
    if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return False
    
    # Check market hours (9:15 AM to 3:30 PM IST for Indian markets)
    market_open = now.replace(hour=9, minute=15, second=0)
    market_close = now.replace(hour=15, minute=30, second=0)
    
    return market_open <= now <= market_close


def get_next_market_open(timezone: str = "Asia/Kolkata") -> datetime:
    """Get the next market opening time"""
    now = datetime.now()
    
    # If it's weekend, return Monday 9:15 AM
    if now.weekday() >= 5:
        days_until_monday = (7 - now.weekday()) % 7
        next_open = now + timedelta(days=days_until_monday)
        return next_open.replace(hour=9, minute=15, second=0, microsecond=0)
    
    # If market is closed today, return tomorrow 9:15 AM
    market_close = now.replace(hour=15, minute=30, second=0)
    if now > market_close:
        next_open = now + timedelta(days=1)
        return next_open.replace(hour=9, minute=15, second=0, microsecond=0)
    
    # Market opens today at 9:15 AM
    return now.replace(hour=9, minute=15, second=0, microsecond=0)


def validate_symbol(symbol: str) -> bool:
    """Validate stock symbol format"""
    if not symbol:
        return False
    
    # Basic validation: alphanumeric, 1-10 characters
    return symbol.isalnum() and 1 <= len(symbol) <= 10


def parse_timeframe(timeframe: str) -> Optional[int]:
    """
    Parse timeframe string to minutes
    
    Examples:
        "1m" -> 1
        "5m" -> 5
        "1h" -> 60
        "1d" -> 1440
    """
    timeframe = timeframe.lower()
    
    if timeframe.endswith('m'):
        return int(timeframe[:-1])
    elif timeframe.endswith('h'):
        return int(timeframe[:-1]) * 60
    elif timeframe.endswith('d'):
        return int(timeframe[:-1]) * 1440
    elif timeframe.endswith('w'):
        return int(timeframe[:-1]) * 10080
    
    return None


def group_by_key(items: List[Dict], key: str) -> Dict[str, List[Dict]]:
    """Group list of dictionaries by a key"""
    grouped = {}
    
    for item in items:
        group_key = item.get(key)
        if group_key not in grouped:
            grouped[group_key] = []
        grouped[group_key].append(item)
    
    return grouped


def calculate_drawdown(peak: float, current: float) -> float:
    """Calculate drawdown percentage from peak"""
    if peak == 0:
        return 0.0
    
    return ((current - peak) / peak) * 100


def calculate_sharpe_ratio(
    returns: List[float],
    risk_free_rate: float = 0.02
) -> float:
    """
    Calculate Sharpe ratio
    
    Args:
        returns: List of period returns
        risk_free_rate: Annual risk-free rate (default 2%)
    
    Returns:
        Sharpe ratio
    """
    if not returns or len(returns) < 2:
        return 0.0
    
    import numpy as np
    
    returns_array = np.array(returns)
    excess_returns = returns_array - (risk_free_rate / 252)  # Daily risk-free rate
    
    if np.std(excess_returns) == 0:
        return 0.0
    
    sharpe = np.mean(excess_returns) / np.std(excess_returns)
    return sharpe * np.sqrt(252)  # Annualized
