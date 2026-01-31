"""
Order Block Detection Service
Implements LuxAlgo-style order block detection algorithm
"""
import numpy as np
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging

from ..config import settings
from .market_provider import MarketDataProvider

logger = logging.getLogger(__name__)


class OrderBlockDetector:
    """Order block detector using volume and price action analysis"""
    
    def __init__(self):
        self.market_provider = MarketDataProvider()
        self.volume_threshold = settings.VOLUME_PERCENTILE_THRESHOLD
        self.min_strength = settings.ORDER_BLOCK_MIN_STRENGTH
    
    async def detect_order_blocks(
        self,
        symbol: str,
        timeframe: str = "5m",
        lookback_periods: int = 100,
        min_strength: float = 0.6
    ) -> List[Dict]:
        """
        Detect order blocks for a symbol
        
        Returns list of order blocks with signal strength and risk metrics
        """
        try:
            # Fetch historical data
            historical_data = await self.market_provider.get_historical_data(
                symbol=symbol,
                timeframe=timeframe,
                limit=lookback_periods
            )
            
            if not historical_data or len(historical_data) < 20:
                logger.warning(f"Insufficient data for {symbol}")
                return []
            
            # Convert to numpy arrays for analysis
            closes = np.array([d['close'] for d in historical_data])
            highs = np.array([d['high'] for d in historical_data])
            lows = np.array([d['low'] for d in historical_data])
            volumes = np.array([d['volume'] for d in historical_data])
            
            # Step 1: Identify volume spikes
            volume_spikes = self._find_volume_spikes(volumes, historical_data)
            
            # Step 2: Analyze price momentum
            momentum_data = self._analyze_momentum(closes, highs, lows)
            
            # Step 3: Calculate support/resistance levels
            sr_levels = self._calculate_support_resistance(closes, highs, lows)
            
            # Step 4: Generate order blocks
            order_blocks = []
            
            for spike in volume_spikes:
                block = self._create_order_block(
                    spike_data=spike,
                    momentum_data=momentum_data,
                    sr_levels=sr_levels,
                    symbol=symbol,
                    timeframe=timeframe
                )
                
                if block and block['signal_strength'] >= min_strength:
                    order_blocks.append(block)
            
            # Sort by signal strength
            order_blocks.sort(key=lambda x: x['signal_strength'], reverse=True)
            
            return order_blocks
            
        except Exception as e:
            logger.error(f"Error detecting order blocks for {symbol}: {e}")
            raise
    
    def _find_volume_spikes(self, volumes: np.ndarray, historical_data: List[Dict]) -> List[Dict]:
        """
        Identify volume spikes above threshold percentile
        """
        volume_threshold = np.percentile(volumes, self.volume_threshold)
        
        spikes = []
        for i, volume in enumerate(volumes):
            if volume > volume_threshold:
                spikes.append({
                    'index': i,
                    'volume': volume,
                    'data': historical_data[i],
                    'volume_ratio': volume / np.mean(volumes)
                })
        
        return spikes
    
    def _analyze_momentum(
        self,
        closes: np.ndarray,
        highs: np.ndarray,
        lows: np.ndarray
    ) -> Dict:
        """
        Analyze price momentum using various indicators
        """
        # Calculate RSI
        rsi = self._calculate_rsi(closes)
        
        # Calculate moving averages
        sma_20 = np.mean(closes[-20:]) if len(closes) >= 20 else closes[-1]
        sma_50 = np.mean(closes[-50:]) if len(closes) >= 50 else closes[-1]
        
        # Calculate ATR (Average True Range)
        atr = self._calculate_atr(highs, lows, closes)
        
        return {
            'rsi': rsi,
            'sma_20': sma_20,
            'sma_50': sma_50,
            'atr': atr,
            'trend': 'bullish' if sma_20 > sma_50 else 'bearish'
        }
    
    def _calculate_support_resistance(
        self,
        closes: np.ndarray,
        highs: np.ndarray,
        lows: np.ndarray
    ) -> Dict:
        """
        Calculate dynamic support and resistance levels
        """
        # Find local maxima and minima
        resistance_levels = []
        support_levels = []
        
        window = 5
        for i in range(window, len(highs) - window):
            # Check for resistance (local high)
            if highs[i] == max(highs[i-window:i+window+1]):
                resistance_levels.append(highs[i])
            
            # Check for support (local low)
            if lows[i] == min(lows[i-window:i+window+1]):
                support_levels.append(lows[i])
        
        return {
            'resistance': resistance_levels[-3:] if resistance_levels else [],
            'support': support_levels[-3:] if support_levels else [],
            'current_price': closes[-1]
        }
    
    def _create_order_block(
        self,
        spike_data: Dict,
        momentum_data: Dict,
        sr_levels: Dict,
        symbol: str,
        timeframe: str
    ) -> Optional[Dict]:
        """
        Create order block from spike and analysis data
        """
        candle = spike_data['data']
        volume_ratio = spike_data['volume_ratio']
        
        # Determine block type
        is_bullish = candle['close'] > candle['open']
        block_type = "bullish" if is_bullish else "bearish"
        
        # Calculate signal strength (0.0 to 1.0)
        strength_factors = []
        
        # Volume strength (0-0.3)
        volume_strength = min(volume_ratio / 5.0, 0.3)
        strength_factors.append(volume_strength)
        
        # Momentum alignment (0-0.3)
        momentum_aligned = (
            (is_bullish and momentum_data['trend'] == 'bullish') or
            (not is_bullish and momentum_data['trend'] == 'bearish')
        )
        momentum_strength = 0.3 if momentum_aligned else 0.1
        strength_factors.append(momentum_strength)
        
        # RSI confirmation (0-0.2)
        rsi = momentum_data['rsi']
        if is_bullish and rsi < 40:
            rsi_strength = 0.2
        elif not is_bullish and rsi > 60:
            rsi_strength = 0.2
        else:
            rsi_strength = 0.1
        strength_factors.append(rsi_strength)
        
        # Support/Resistance proximity (0-0.2)
        price = candle['close']
        sr_strength = 0.0
        
        if is_bullish and sr_levels['support']:
            nearest_support = min(sr_levels['support'], key=lambda x: abs(x - price))
            if abs(price - nearest_support) / price < 0.02:  # Within 2%
                sr_strength = 0.2
        elif not is_bullish and sr_levels['resistance']:
            nearest_resistance = min(sr_levels['resistance'], key=lambda x: abs(x - price))
            if abs(price - nearest_resistance) / price < 0.02:
                sr_strength = 0.2
        
        strength_factors.append(sr_strength)
        
        signal_strength = sum(strength_factors)
        
        # Calculate risk metrics
        atr = momentum_data['atr']
        price_level = candle['close']
        
        if is_bullish:
            stop_loss = price_level - (2 * atr)
            take_profit = price_level + (3 * atr)
        else:
            stop_loss = price_level + (2 * atr)
            take_profit = price_level - (3 * atr)
        
        risk_reward_ratio = abs(take_profit - price_level) / abs(stop_loss - price_level)
        
        return {
            'symbol': symbol,
            'timeframe': timeframe,
            'block_type': block_type,
            'price_level': price_level,
            'volume': spike_data['volume'],
            'signal_strength': round(signal_strength, 2),
            'confidence': round(signal_strength * 0.9, 2),  # Slightly lower than strength
            'stop_loss': round(stop_loss, 2),
            'take_profit': round(take_profit, 2),
            'risk_reward_ratio': round(risk_reward_ratio, 2),
            'detected_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'is_valid': True
        }
    
    def _calculate_rsi(self, closes: np.ndarray, period: int = 14) -> float:
        """Calculate Relative Strength Index"""
        if len(closes) < period + 1:
            return 50.0
        
        deltas = np.diff(closes)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return round(rsi, 2)
    
    def _calculate_atr(
        self,
        highs: np.ndarray,
        lows: np.ndarray,
        closes: np.ndarray,
        period: int = 14
    ) -> float:
        """Calculate Average True Range"""
        if len(highs) < period + 1:
            return np.mean(highs - lows)
        
        tr_list = []
        for i in range(1, len(highs)):
            tr = max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i-1]),
                abs(lows[i] - closes[i-1])
            )
            tr_list.append(tr)
        
        atr = np.mean(tr_list[-period:])
        return round(atr, 2)
