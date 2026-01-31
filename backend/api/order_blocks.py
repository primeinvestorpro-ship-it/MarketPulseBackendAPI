"""
Order Block Detection API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import User, OrderBlock as OrderBlockModel
from ..api.auth import get_current_user
from ..services.order_block_detector import OrderBlockDetector

router = APIRouter()
detector = OrderBlockDetector()


class OrderBlock(BaseModel):
    """Order block response"""
    id: Optional[int] = None
    symbol: str
    timeframe: str
    block_type: str  # "bullish" or "bearish"
    price_level: float
    volume: float
    signal_strength: float
    confidence: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    risk_reward_ratio: Optional[float] = None
    detected_at: datetime
    
    class Config:
        from_attributes = True


class OrderBlockAnalysisRequest(BaseModel):
    """Request to analyze a symbol for order blocks"""
    symbol: str
    timeframe: str = "5m"
    lookback_periods: int = 100


class OrderBlockScanRequest(BaseModel):
    """Request to scan multiple symbols"""
    symbols: List[str]
    timeframe: str = "5m"
    min_strength: float = 0.6


class OrderBlockScanResult(BaseModel):
    """Scan result with opportunities"""
    symbol: str
    blocks: List[OrderBlock]
    best_opportunity: Optional[OrderBlock] = None


@router.get("/{symbol}", response_model=List[OrderBlock])
async def get_order_blocks(
    symbol: str,
    timeframe: str = Query("5m", regex="^(1m|5m|15m|30m|1h|4h|1d)$"),
    min_strength: float = Query(0.6, ge=0.0, le=1.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detected order blocks for a symbol
    
    - **symbol**: Stock symbol
    - **timeframe**: Candlestick interval
    - **min_strength**: Minimum signal strength (0.0 to 1.0)
    """
    try:
        # Check cache first
        cached_blocks = db.query(OrderBlockModel).filter(
            OrderBlockModel.symbol == symbol,
            OrderBlockModel.timeframe == timeframe,
            OrderBlockModel.is_valid == True,
            OrderBlockModel.signal_strength >= min_strength
        ).all()
        
        if cached_blocks:
            return cached_blocks
        
        # Detect new order blocks
        blocks = await detector.detect_order_blocks(
            symbol=symbol,
            timeframe=timeframe,
            min_strength=min_strength
        )
        
        # Cache results
        for block_data in blocks:
            block = OrderBlockModel(**block_data)
            db.add(block)
        
        db.commit()
        
        return blocks
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=List[OrderBlock])
async def analyze_symbol(
    request: OrderBlockAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Analyze a specific symbol for order blocks
    
    Performs fresh analysis without using cache
    """
    try:
        blocks = await detector.detect_order_blocks(
            symbol=request.symbol,
            timeframe=request.timeframe,
            lookback_periods=request.lookback_periods
        )
        
        return blocks
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scan", response_model=List[OrderBlockScanResult])
async def scan_opportunities(
    request: OrderBlockScanRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Scan multiple symbols for order block opportunities
    
    Returns symbols with the strongest signals
    """
    try:
        results = []
        
        for symbol in request.symbols:
            blocks = await detector.detect_order_blocks(
                symbol=symbol,
                timeframe=request.timeframe,
                min_strength=request.min_strength
            )
            
            if blocks:
                # Find best opportunity
                best = max(blocks, key=lambda b: b['signal_strength'])
                
                results.append({
                    "symbol": symbol,
                    "blocks": blocks,
                    "best_opportunity": best
                })
        
        # Sort by best opportunity strength
        results.sort(
            key=lambda r: r['best_opportunity']['signal_strength'] if r['best_opportunity'] else 0,
            reverse=True
        )
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-opportunities", response_model=List[OrderBlockScanResult])
async def get_top_opportunities(
    limit: int = Query(10, ge=1, le=50),
    timeframe: str = Query("5m", regex="^(1m|5m|15m|30m|1h|4h|1d)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get top order block opportunities from cache
    
    Returns the strongest signals across all symbols
    """
    try:
        # Get top opportunities from database
        opportunities = db.query(OrderBlockModel).filter(
            OrderBlockModel.timeframe == timeframe,
            OrderBlockModel.is_valid == True
        ).order_by(
            OrderBlockModel.signal_strength.desc()
        ).limit(limit).all()
        
        # Group by symbol
        results = {}
        for block in opportunities:
            if block.symbol not in results:
                results[block.symbol] = {
                    "symbol": block.symbol,
                    "blocks": [],
                    "best_opportunity": None
                }
            
            results[block.symbol]["blocks"].append(block)
            
            if not results[block.symbol]["best_opportunity"] or \
               block.signal_strength > results[block.symbol]["best_opportunity"].signal_strength:
                results[block.symbol]["best_opportunity"] = block
        
        return list(results.values())
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
