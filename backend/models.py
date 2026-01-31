"""
SQLAlchemy database models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from .database import Base


class TradeDirection(str, enum.Enum):
    """Trade direction enum"""
    LONG = "LONG"
    SHORT = "SHORT"


class TradeStatus(str, enum.Enum):
    """Trade status enum"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"


class AlertType(str, enum.Enum):
    """Alert type enum"""
    PRICE = "PRICE"
    ORDER_BLOCK = "ORDER_BLOCK"
    VOLUME = "VOLUME"
    INDICATOR = "INDICATOR"


class User(Base):
    """User model for authentication and profile"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    firebase_uid = Column(String(128), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    display_name = Column(String(255))
    photo_url = Column(String(512))
    
    # Paper trading balance
    paper_balance = Column(Float, default=100000.0)
    
    # FCM token for push notifications
    fcm_token = Column(String(512))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    paper_trades = relationship("PaperTrade", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="user", cascade="all, delete-orphan")
    watchlist = relationship("WatchlistItem", back_populates="user", cascade="all, delete-orphan")


class PaperTrade(Base):
    """Paper trading model"""
    __tablename__ = "paper_trades"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Trade details
    symbol = Column(String(20), nullable=False, index=True)
    direction = Column(Enum(TradeDirection), nullable=False)
    status = Column(Enum(TradeStatus), default=TradeStatus.OPEN, index=True)
    
    # Pricing
    quantity = Column(Integer, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float)
    
    # Risk management
    stop_loss = Column(Float)
    take_profit = Column(Float)
    
    # P&L
    realized_pnl = Column(Float, default=0.0)
    unrealized_pnl = Column(Float, default=0.0)
    
    # Timestamps
    opened_at = Column(DateTime(timezone=True), server_default=func.now())
    closed_at = Column(DateTime(timezone=True))
    
    # Notes
    notes = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="paper_trades")


class Alert(Base):
    """Price and indicator alerts"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Alert details
    symbol = Column(String(20), nullable=False, index=True)
    alert_type = Column(Enum(AlertType), nullable=False)
    
    # Conditions
    condition = Column(String(50))  # "above", "below", "crosses"
    target_value = Column(Float)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    triggered_at = Column(DateTime(timezone=True))
    
    # Message
    message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="alerts")


class WatchlistItem(Base):
    """User watchlist items"""
    __tablename__ = "watchlist_items"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Stock details
    symbol = Column(String(20), nullable=False, index=True)
    name = Column(String(255))
    
    # Order
    position = Column(Integer, default=0)
    
    # Timestamps
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="watchlist")


class OrderBlock(Base):
    """Detected order blocks for caching"""
    __tablename__ = "order_blocks"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Symbol and timeframe
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False)
    
    # Order block details
    block_type = Column(String(20))  # "bullish" or "bearish"
    price_level = Column(Float, nullable=False)
    volume = Column(Float)
    
    # Strength metrics
    signal_strength = Column(Float)  # 0.0 to 1.0
    confidence = Column(Float)  # 0.0 to 1.0
    
    # Risk metrics
    stop_loss = Column(Float)
    take_profit = Column(Float)
    risk_reward_ratio = Column(Float)
    
    # Timestamps
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    
    # Status
    is_valid = Column(Boolean, default=True, index=True)


class MarketData(Base):
    """Cached market data"""
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Symbol
    symbol = Column(String(20), nullable=False, index=True)
    
    # OHLCV data
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    
    # Timeframe
    timeframe = Column(String(10), nullable=False)  # "1m", "5m", "1h", "1d"
    
    # Metadata
    cached_at = Column(DateTime(timezone=True), server_default=func.now())
