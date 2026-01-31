"""
Paper Trading Engine Service
Handles paper trading logic, P&L calculations, and portfolio management
"""
from sqlalchemy.orm import Session
from typing import Dict
from datetime import datetime
import logging

from ..models import User, PaperTrade, TradeStatus, TradeDirection
from .market_provider import MarketDataProvider

logger = logging.getLogger(__name__)


class PaperTradingEngine:
    """Paper trading engine for simulated trading"""
    
    def __init__(self):
        self.market_provider = MarketDataProvider()
    
    async def update_unrealized_pnl(self, trade: PaperTrade, db: Session) -> float:
        """
        Update unrealized P&L for an open trade
        """
        try:
            # Get current price
            quote = await self.market_provider.get_stock_quote(trade.symbol)
            
            if not quote:
                logger.warning(f"Could not fetch quote for {trade.symbol}")
                return trade.unrealized_pnl
            
            current_price = quote['price']
            
            # Calculate P&L based on direction
            if trade.direction == TradeDirection.LONG:
                pnl = (current_price - trade.entry_price) * trade.quantity
            else:  # SHORT
                pnl = (trade.entry_price - current_price) * trade.quantity
            
            trade.unrealized_pnl = round(pnl, 2)
            db.commit()
            
            return trade.unrealized_pnl
            
        except Exception as e:
            logger.error(f"Error updating unrealized P&L: {e}")
            return trade.unrealized_pnl
    
    async def close_trade(
        self,
        trade: PaperTrade,
        exit_price: float,
        db: Session
    ) -> float:
        """
        Close a trade and calculate realized P&L
        """
        try:
            # Calculate realized P&L
            if trade.direction == TradeDirection.LONG:
                pnl = (exit_price - trade.entry_price) * trade.quantity
            else:  # SHORT
                pnl = (trade.entry_price - exit_price) * trade.quantity
            
            # Update trade
            trade.exit_price = exit_price
            trade.realized_pnl = round(pnl, 2)
            trade.unrealized_pnl = 0.0
            trade.status = TradeStatus.CLOSED
            trade.closed_at = datetime.utcnow()
            
            db.commit()
            
            logger.info(f"Closed trade {trade.id} with P&L: {pnl}")
            
            return pnl
            
        except Exception as e:
            logger.error(f"Error closing trade: {e}")
            raise
    
    async def check_stop_loss_take_profit(self, trade: PaperTrade, db: Session) -> bool:
        """
        Check if stop loss or take profit has been hit
        Returns True if trade was closed
        """
        try:
            # Get current price
            quote = await self.market_provider.get_stock_quote(trade.symbol)
            
            if not quote:
                return False
            
            current_price = quote['price']
            
            # Check stop loss
            if trade.stop_loss:
                if trade.direction == TradeDirection.LONG and current_price <= trade.stop_loss:
                    await self.close_trade(trade, current_price, db)
                    logger.info(f"Stop loss hit for trade {trade.id}")
                    return True
                elif trade.direction == TradeDirection.SHORT and current_price >= trade.stop_loss:
                    await self.close_trade(trade, current_price, db)
                    logger.info(f"Stop loss hit for trade {trade.id}")
                    return True
            
            # Check take profit
            if trade.take_profit:
                if trade.direction == TradeDirection.LONG and current_price >= trade.take_profit:
                    await self.close_trade(trade, current_price, db)
                    logger.info(f"Take profit hit for trade {trade.id}")
                    return True
                elif trade.direction == TradeDirection.SHORT and current_price <= trade.take_profit:
                    await self.close_trade(trade, current_price, db)
                    logger.info(f"Take profit hit for trade {trade.id}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking SL/TP: {e}")
            return False
    
    async def get_portfolio_summary(self, user: User, db: Session) -> Dict:
        """
        Get portfolio summary statistics
        """
        try:
            # Get all trades
            all_trades = db.query(PaperTrade).filter(
                PaperTrade.user_id == user.id
            ).all()
            
            open_trades = [t for t in all_trades if t.status == TradeStatus.OPEN]
            closed_trades = [t for t in all_trades if t.status == TradeStatus.CLOSED]
            
            # Update unrealized P&L for open trades
            for trade in open_trades:
                await self.update_unrealized_pnl(trade, db)
            
            # Calculate invested amount
            invested_amount = sum(
                trade.quantity * trade.entry_price
                for trade in open_trades
            )
            
            # Calculate total P&L
            realized_pnl = sum(trade.realized_pnl for trade in closed_trades)
            unrealized_pnl = sum(trade.unrealized_pnl for trade in open_trades)
            total_pnl = realized_pnl + unrealized_pnl
            
            # Calculate total balance
            total_balance = user.paper_balance + invested_amount + unrealized_pnl
            
            # Calculate P&L percentage
            initial_balance = 100000.0  # Default initial balance
            total_pnl_percent = (total_pnl / initial_balance) * 100
            
            # Calculate win rate
            winning_trades = [t for t in closed_trades if t.realized_pnl > 0]
            win_rate = (len(winning_trades) / len(closed_trades) * 100) if closed_trades else 0.0
            
            # Find best and worst trades
            best_trade = max(closed_trades, key=lambda t: t.realized_pnl) if closed_trades else None
            worst_trade = min(closed_trades, key=lambda t: t.realized_pnl) if closed_trades else None
            
            return {
                'total_balance': round(total_balance, 2),
                'available_balance': round(user.paper_balance, 2),
                'invested_amount': round(invested_amount, 2),
                'total_pnl': round(total_pnl, 2),
                'total_pnl_percent': round(total_pnl_percent, 2),
                'open_trades': len(open_trades),
                'closed_trades': len(closed_trades),
                'win_rate': round(win_rate, 2),
                'best_trade': best_trade,
                'worst_trade': worst_trade
            }
            
        except Exception as e:
            logger.error(f"Error getting portfolio summary: {e}")
            raise
