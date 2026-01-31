"""
Application configuration and environment variables
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "MarketPulse API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "postgresql://localhost/marketpulse"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis Cache
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL: int = 300  # 5 minutes
    
    # Firebase Authentication
    FIREBASE_PROJECT_ID: str = "marketpulse-4b43d"
    FIREBASE_CREDENTIALS_PATH: Optional[str] = None
    
    # Market Data APIs
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    YAHOO_FINANCE_API_KEY: Optional[str] = None
    FINANCIAL_MODELING_API_KEY: Optional[str] = None
    
    # API Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8080",
        "https://marketpulse.app"
    ]
    
    # Push Notifications
    FCM_SERVER_KEY: Optional[str] = None
    
    # Order Block Detection
    VOLUME_PERCENTILE_THRESHOLD: float = 95.0
    ORDER_BLOCK_MIN_STRENGTH: float = 0.6
    
    # Paper Trading
    INITIAL_PAPER_BALANCE: float = 100000.0
    MAX_POSITION_SIZE: float = 0.1  # 10% of portfolio
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Export settings instance
settings = get_settings()
