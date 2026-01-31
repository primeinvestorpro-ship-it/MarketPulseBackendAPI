"""
Paper Trading API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, validator
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import User, PaperTrade, TradeDirection, TradeStatus
from ..api.auth import get_current_user
from ..services.paper_trading_engine import PaperTradingEngine

router = APIRouter()
trading_engine = PaperTradingEngine()


class CreateTradeRequest(BaseModel):
    """Request to create a new paper trade"""
    symbol: str
    direction: TradeDirection
    quantity: int
    entry_price: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    notes: Optional[str] = None
    
    @validator('quantity')
    def quantity_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v
    
    @validator('entry_price', 'stop_loss', 'take_profit')
    def price_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Price must be positive')
        return v


class TradeResponse(BaseModel):
    """Paper trade response"""
    id: int
    symbol: str
    direction: TradeDirection
    status: TradeStatus
    quantity: int
    entry_price: float
    exit_price: Optional[float]
    stop_loss: Optional[float]
    take_profit: Optional[float]
    realized_pnl: float
    unrealized_pnl: float
    opened_at: datetime
    closed_at: Optional[datetime]
    notes: Optional[str]
    
    class Config:
        from_attributes = True


class PortfolioSummary(BaseModel):
    """Portfolio summary statistics"""
    total_balance: float
    available_balance: float
    invested_amount: float
    total_pnl: float
    total_pnl_percent: float
    open_trades: int
    closed_trades: int
    win_rate: float
    best_trade: Optional[TradeResponse]
    worst_trade: Optional[TradeResponse]


@router.get("", response_model=List[TradeResponse])
async def get_trades(
    status: Optional[TradeStatus] = None,
    symbol: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's paper trades
    
    - **status**: Filter by trade status (OPEN, CLOSED, CANCELLED)
    - **symbol**: Filter by symbol
    - **limit**: Maximum number of trades to return
    """
    query = db.query(PaperTrade).filter(PaperTrade.user_id == current_user.id)
    
    if status:
        query = query.filter(PaperTrade.status == status)
    
    if symbol:
        query = query.filter(PaperTrade.symbol == symbol)
    
    trades = query.order_by(PaperTrade.opened_at.desc()).limit(limit).all()
    
    # Update unrealized P&L for open trades
    for trade in trades:
        if trade.status == TradeStatus.OPEN:
            await trading_engine.update_unrealized_pnl(trade, db)
    
    return trades


@router.post("", response_model=TradeResponse)
async def create_trade(
    request: CreateTradeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new paper trade
    
    Validates available balance and position sizing
    """
    try:
        # Calculate trade value
        trade_value = request.quantity * request.entry_price
        
        # Check available balance
        if trade_value > current_user.paper_balance:
            raise HTTPException(
                status_code=400,
                detail="Insufficient balance for this trade"
            )
        
        # Create trade
        trade = PaperTrade(
            user_id=current_user.id,
            symbol=request.symbol,
            direction=request.direction,
            quantity=request.quantity,
            entry_price=request.entry_price,
            stop_loss=request.stop_loss,
            take_profit=request.take_profit,
            notes=request.notes,
            status=TradeStatus.OPEN
        )
        
        db.add(trade)
        
        # Update user balance
        current_user.paper_balance -= trade_value
        
        db.commit()
        db.refresh(trade)
        
        return trade
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{trade_id}/close", response_model=TradeResponse)
async def close_trade(
    trade_id: int,
    exit_price: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Close an open paper trade
    
    Calculates realized P&L and updates user balance
    """
    try:
        # Get trade
        trade = db.query(PaperTrade).filter(
            PaperTrade.id == trade_id,
            PaperTrade.user_id == current_user.id
        ).first()
        
        if not trade:
            raise HTTPException(status_code=404, detail="Trade not found")
        
        if trade.status != TradeStatus.OPEN:
            raise HTTPException(status_code=400, detail="Trade is not open")
        
        # Calculate P&L
        pnl = await trading_engine.close_trade(trade, exit_price, db)
        
        # Update user balance
        trade_value = trade.quantity * exit_price
        current_user.paper_balance += trade_value
        
        db.commit()
        db.refresh(trade)
        
        return trade
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{trade_id}")
async def cancel_trade(
    trade_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cancel an open paper trade
    
    Returns invested amount to user balance
    """
    try:
        # Get trade
        trade = db.query(PaperTrade).filter(
            PaperTrade.id == trade_id,
            PaperTrade.user_id == current_user.id
        ).first()
        
        if not trade:
            raise HTTPException(status_code=404, detail="Trade not found")
        
        if trade.status != TradeStatus.OPEN:
            raise HTTPException(status_code=400, detail="Trade is not open")
        
        # Return balance
        trade_value = trade.quantity * trade.entry_price
        current_user.paper_balance += trade_value
        
        # Update trade status
        trade.status = TradeStatus.CANCELLED
        trade.closed_at = datetime.utcnow()
        
        db.commit()
        
        return {"message": "Trade cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/portfolio/summary", response_model=PortfolioSummary)
async def get_portfolio_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get portfolio summary statistics
    
    Includes balance, P&L, win rate, and best/worst trades
    """
    try:
        summary = await trading_engine.get_portfolio_summary(current_user, db)
        return summary
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
