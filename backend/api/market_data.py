"""
Market Data API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import User
from ..api.auth import get_current_user
from ..services.market_provider import MarketDataProvider

router = APIRouter()
market_provider = MarketDataProvider()


class MarketMetrics(BaseModel):
    """Market metrics response"""
    vix: float
    put_call_ratio: float
    advance_decline_ratio: float
    market_sentiment: str
    timestamp: datetime


class IndexQuote(BaseModel):
    """Index quote response"""
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float
    timestamp: datetime


class StockQuote(BaseModel):
    """Stock quote response"""
    symbol: str
    name: str
    price: float
    open: float
    high: float
    low: float
    volume: int
    change: float
    change_percent: float
    timestamp: datetime


class OHLCVData(BaseModel):
    """OHLCV candlestick data"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class HistoricalDataResponse(BaseModel):
    """Historical data response"""
    symbol: str
    timeframe: str
    data: List[OHLCVData]


@router.get("/metrics", response_model=MarketMetrics)
async def get_market_metrics(
    current_user: User = Depends(get_current_user)
):
    """
    Get current market metrics (VIX, PCR, A/D ratio)
    """
    try:
        metrics = await market_provider.get_market_metrics()
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/indices", response_model=List[IndexQuote])
async def get_indices(
    current_user: User = Depends(get_current_user)
):
    """
    Get major market indices (NIFTY, SENSEX, etc.)
    """
    try:
        indices = await market_provider.get_indices()
        return indices
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{symbol}", response_model=StockQuote)
async def get_stock_quote(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get real-time stock quote
    """
    try:
        quote = await market_provider.get_stock_quote(symbol)
        if not quote:
            raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
        return quote
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/historical/{symbol}", response_model=HistoricalDataResponse)
async def get_historical_data(
    symbol: str,
    timeframe: str = Query("5m", regex="^(1m|5m|15m|30m|1h|4h|1d)$"),
    period: str = Query("1d", regex="^(1d|5d|1mo|3mo|6mo|1y|5y)$"),
    limit: Optional[int] = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user)
):
    """
    Get historical OHLCV data for a symbol
    
    - **timeframe**: Candlestick interval (1m, 5m, 15m, 30m, 1h, 4h, 1d)
    - **period**: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 5y)
    - **limit**: Maximum number of candles to return
    """
    try:
        data = await market_provider.get_historical_data(
            symbol=symbol,
            timeframe=timeframe,
            period=period,
            limit=limit
        )
        
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_stocks(
    query: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    """
    Search for stocks by symbol or name
    """
    try:
        results = await market_provider.search_stocks(query, limit)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
