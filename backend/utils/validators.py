"""
Data validation utilities
"""
from typing import Optional
import re


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_symbol(symbol: str) -> tuple[bool, Optional[str]]:
    """
    Validate stock symbol
    
    Returns:
        (is_valid, error_message)
    """
    if not symbol:
        return False, "Symbol cannot be empty"
    
    if not symbol.isalnum():
        return False, "Symbol must be alphanumeric"
    
    if len(symbol) < 1 or len(symbol) > 10:
        return False, "Symbol must be 1-10 characters"
    
    return True, None


def validate_price(price: float) -> tuple[bool, Optional[str]]:
    """
    Validate price value
    
    Returns:
        (is_valid, error_message)
    """
    if price <= 0:
        return False, "Price must be positive"
    
    if price > 1000000:
        return False, "Price exceeds maximum allowed value"
    
    return True, None


def validate_quantity(quantity: int) -> tuple[bool, Optional[str]]:
    """
    Validate trade quantity
    
    Returns:
        (is_valid, error_message)
    """
    if quantity <= 0:
        return False, "Quantity must be positive"
    
    if quantity > 100000:
        return False, "Quantity exceeds maximum allowed value"
    
    return True, None


def validate_timeframe(timeframe: str) -> tuple[bool, Optional[str]]:
    """
    Validate timeframe format
    
    Returns:
        (is_valid, error_message)
    """
    valid_timeframes = ["1m", "5m", "15m", "30m", "1h", "4h", "1d", "1w"]
    
    if timeframe not in valid_timeframes:
        return False, f"Invalid timeframe. Must be one of: {', '.join(valid_timeframes)}"
    
    return True, None


def validate_percentage(value: float, min_val: float = 0.0, max_val: float = 100.0) -> tuple[bool, Optional[str]]:
    """
    Validate percentage value
    
    Returns:
        (is_valid, error_message)
    """
    if value < min_val or value > max_val:
        return False, f"Percentage must be between {min_val} and {max_val}"
    
    return True, None


def validate_stop_loss_take_profit(
    entry_price: float,
    stop_loss: Optional[float],
    take_profit: Optional[float],
    direction: str
) -> tuple[bool, Optional[str]]:
    """
    Validate stop loss and take profit levels
    
    Returns:
        (is_valid, error_message)
    """
    if stop_loss is not None:
        if direction == "LONG":
            if stop_loss >= entry_price:
                return False, "Stop loss must be below entry price for LONG trades"
        else:  # SHORT
            if stop_loss <= entry_price:
                return False, "Stop loss must be above entry price for SHORT trades"
    
    if take_profit is not None:
        if direction == "LONG":
            if take_profit <= entry_price:
                return False, "Take profit must be above entry price for LONG trades"
        else:  # SHORT
            if take_profit >= entry_price:
                return False, "Take profit must be below entry price for SHORT trades"
    
    # Check risk/reward ratio
    if stop_loss is not None and take_profit is not None:
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)
        
        if reward / risk < 0.5:
            return False, "Risk/reward ratio too low (minimum 0.5:1)"
    
    return True, None


def validate_alert_condition(condition: str) -> tuple[bool, Optional[str]]:
    """
    Validate alert condition
    
    Returns:
        (is_valid, error_message)
    """
    valid_conditions = ["above", "below", "crosses", "crosses_above", "crosses_below"]
    
    if condition not in valid_conditions:
        return False, f"Invalid condition. Must be one of: {', '.join(valid_conditions)}"
    
    return True, None


def validate_fcm_token(token: str) -> tuple[bool, Optional[str]]:
    """
    Validate FCM token format
    
    Returns:
        (is_valid, error_message)
    """
    if not token:
        return False, "FCM token cannot be empty"
    
    if len(token) < 50:
        return False, "FCM token appears to be invalid (too short)"
    
    return True, None


def sanitize_string(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input string
    
    Removes potentially dangerous characters and limits length
    """
    if not text:
        return ""
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Limit length
    text = text[:max_length]
    
    # Strip whitespace
    text = text.strip()
    
    return text


def validate_pagination(page: int, limit: int) -> tuple[bool, Optional[str]]:
    """
    Validate pagination parameters
    
    Returns:
        (is_valid, error_message)
    """
    if page < 1:
        return False, "Page must be >= 1"
    
    if limit < 1 or limit > 200:
        return False, "Limit must be between 1 and 200"
    
    return True, None
