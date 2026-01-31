"""
Market Scanner API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import User, WatchlistItem
from ..api.auth import get_current_user
from ..services.market_provider import MarketDataProvider

router = APIRouter()
market_provider = MarketDataProvider()


class ScannerFilter(BaseModel):
    """Scanner filter criteria"""
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_volume: Optional[int] = None
    min_change_percent: Optional[float] = None
    max_change_percent: Optional[float] = None


class ScanResult(BaseModel):
    """Scanner result"""
    symbol: str
    name: str
    price: float
    change_percent: float
    volume: int
    signal_strength: Optional[float] = None


class WatchlistItemResponse(BaseModel):
    """Watchlist item response"""
    id: int
    symbol: str
    name: Optional[str]
    position: int
    added_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/scan", response_model=List[ScanResult])
async def scan_market(
    filters: ScannerFilter,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user)
):
    """
    Scan market with custom filters
    
    Returns stocks matching the criteria
    """
    try:
        results = await market_provider.scan_market(filters, limit)
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-gainers", response_model=List[ScanResult])
async def get_top_gainers(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    """
    Get top gaining stocks
    """
    try:
        gainers = await market_provider.get_top_gainers(limit)
        return gainers
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-losers", response_model=List[ScanResult])
async def get_top_losers(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    """
    Get top losing stocks
    """
    try:
        losers = await market_provider.get_top_losers(limit)
        return losers
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/most-active", response_model=List[ScanResult])
async def get_most_active(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    """
    Get most active stocks by volume
    """
    try:
        active = await market_provider.get_most_active(limit)
        return active
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Watchlist endpoints
@router.get("/watchlist", response_model=List[WatchlistItemResponse])
async def get_watchlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's watchlist
    """
    watchlist = db.query(WatchlistItem).filter(
        WatchlistItem.user_id == current_user.id
    ).order_by(WatchlistItem.position).all()
    
    return watchlist


@router.post("/watchlist")
async def add_to_watchlist(
    symbol: str,
    name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add symbol to watchlist
    """
    try:
        # Check if already in watchlist
        existing = db.query(WatchlistItem).filter(
            WatchlistItem.user_id == current_user.id,
            WatchlistItem.symbol == symbol
        ).first()
        
        if existing:
            raise HTTPException(status_code=400, detail="Symbol already in watchlist")
        
        # Get max position
        max_position = db.query(WatchlistItem).filter(
            WatchlistItem.user_id == current_user.id
        ).count()
        
        # Create watchlist item
        item = WatchlistItem(
            user_id=current_user.id,
            symbol=symbol,
            name=name,
            position=max_position
        )
        
        db.add(item)
        db.commit()
        db.refresh(item)
        
        return {"message": "Added to watchlist", "item": item}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/watchlist/{item_id}")
async def remove_from_watchlist(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove symbol from watchlist
    """
    item = db.query(WatchlistItem).filter(
        WatchlistItem.id == item_id,
        WatchlistItem.user_id == current_user.id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    
    db.delete(item)
    db.commit()
    
    return {"message": "Removed from watchlist"}
