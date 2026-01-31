"""
Market Data Provider Service
Aggregates data from multiple sources (Alpha Vantage, Yahoo Finance, etc.)
"""
import httpx
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from functools import lru_cache
import logging

from ..config import settings

logger = logging.getLogger(__name__)


class MarketDataProvider:
    """Market data provider with caching and fallback sources"""
    
    def __init__(self):
        self.alpha_vantage_key = settings.ALPHA_VANTAGE_API_KEY
        self.yahoo_finance_key = settings.YAHOO_FINANCE_API_KEY
        self.cache = {}
        self.cache_ttl = settings.CACHE_TTL
    
    async def get_market_metrics(self) -> Dict:
        """
        Get current market metrics (VIX, PCR, A/D ratio)
        """
        try:
            async with httpx.AsyncClient() as client:
                # Fetch VIX (volatility index)
                vix = await self._fetch_vix(client)
                
                # Calculate Put/Call Ratio
                pcr = await self._calculate_pcr(client)
                
                # Calculate Advance/Decline Ratio
                ad_ratio = await self._calculate_ad_ratio(client)
                
                # Determine market sentiment
                sentiment = self._determine_sentiment(vix, pcr, ad_ratio)
                
                return {
                    "vix": vix,
                    "put_call_ratio": pcr,
                    "advance_decline_ratio": ad_ratio,
                    "market_sentiment": sentiment,
                    "timestamp": datetime.utcnow()
                }
        except Exception as e:
            logger.error(f"Error fetching market metrics: {e}")
            raise
    
    async def get_indices(self) -> List[Dict]:
        """
        Get major market indices (NIFTY, SENSEX, etc.)
        """
        indices = [
            "^NSEI",  # NIFTY 50
            "^BSESN",  # SENSEX
            "^NSEBANK",  # BANK NIFTY
            "^DJI",  # Dow Jones
            "^GSPC",  # S&P 500
            "^IXIC"  # NASDAQ
        ]
        
        try:
            async with httpx.AsyncClient() as client:
                tasks = [self._fetch_index_quote(client, symbol) for symbol in indices]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Filter out errors
                valid_results = [r for r in results if not isinstance(r, Exception)]
                
                return valid_results
        except Exception as e:
            logger.error(f"Error fetching indices: {e}")
            raise
    
    async def get_stock_quote(self, symbol: str) -> Optional[Dict]:
        """
        Get real-time stock quote
        """
        cache_key = f"quote_{symbol}"
        
        # Check cache
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if datetime.utcnow() - cached_time < timedelta(seconds=self.cache_ttl):
                return cached_data
        
        try:
            async with httpx.AsyncClient() as client:
                quote = await self._fetch_stock_quote(client, symbol)
                
                # Cache result
                self.cache[cache_key] = (quote, datetime.utcnow())
                
                return quote
        except Exception as e:
            logger.error(f"Error fetching stock quote for {symbol}: {e}")
            return None
    
    async def get_historical_data(
        self,
        symbol: str,
        timeframe: str = "5m",
        period: str = "1d",
        limit: int = 100
    ) -> List[Dict]:
        """
        Get historical OHLCV data
        """
        try:
            async with httpx.AsyncClient() as client:
                data = await self._fetch_historical_data(
                    client, symbol, timeframe, period, limit
                )
                return data
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            raise
    
    async def search_stocks(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for stocks by symbol or name
        """
        try:
            async with httpx.AsyncClient() as client:
                results = await self._search_stocks(client, query, limit)
                return results
        except Exception as e:
            logger.error(f"Error searching stocks: {e}")
            raise
    
    async def scan_market(self, filters: Dict, limit: int = 50) -> List[Dict]:
        """
        Scan market with custom filters
        """
        try:
            async with httpx.AsyncClient() as client:
                results = await self._scan_market(client, filters, limit)
                return results
        except Exception as e:
            logger.error(f"Error scanning market: {e}")
            raise
    
    async def get_top_gainers(self, limit: int = 10) -> List[Dict]:
        """Get top gaining stocks"""
        try:
            async with httpx.AsyncClient() as client:
                gainers = await self._fetch_top_gainers(client, limit)
                return gainers
        except Exception as e:
            logger.error(f"Error fetching top gainers: {e}")
            raise
    
    async def get_top_losers(self, limit: int = 10) -> List[Dict]:
        """Get top losing stocks"""
        try:
            async with httpx.AsyncClient() as client:
                losers = await self._fetch_top_losers(client, limit)
                return losers
        except Exception as e:
            logger.error(f"Error fetching top losers: {e}")
            raise
    
    async def get_most_active(self, limit: int = 10) -> List[Dict]:
        """Get most active stocks by volume"""
        try:
            async with httpx.AsyncClient() as client:
                active = await self._fetch_most_active(client, limit)
                return active
        except Exception as e:
            logger.error(f"Error fetching most active: {e}")
            raise
    
    # Private helper methods
    async def _fetch_vix(self, client: httpx.AsyncClient) -> float:
        """Fetch VIX from data source"""
        # Placeholder implementation
        # In production, fetch from actual API
        return 15.5
    
    async def _calculate_pcr(self, client: httpx.AsyncClient) -> float:
        """Calculate Put/Call Ratio"""
        # Placeholder implementation
        return 1.2
    
    async def _calculate_ad_ratio(self, client: httpx.AsyncClient) -> float:
        """Calculate Advance/Decline Ratio"""
        # Placeholder implementation
        return 1.5
    
    def _determine_sentiment(self, vix: float, pcr: float, ad_ratio: float) -> str:
        """Determine market sentiment from metrics"""
        if vix < 15 and ad_ratio > 1.5:
            return "BULLISH"
        elif vix > 25 and ad_ratio < 0.8:
            return "BEARISH"
        else:
            return "NEUTRAL"
    
    async def _fetch_index_quote(self, client: httpx.AsyncClient, symbol: str) -> Dict:
        """Fetch index quote"""
        # Placeholder implementation
        return {
            "symbol": symbol,
            "name": symbol,
            "price": 19500.0,
            "change": 150.0,
            "change_percent": 0.77,
            "timestamp": datetime.utcnow()
        }
    
    async def _fetch_stock_quote(self, client: httpx.AsyncClient, symbol: str) -> Dict:
        """Fetch stock quote"""
        # Placeholder implementation
        return {
            "symbol": symbol,
            "name": symbol,
            "price": 1500.0,
            "open": 1480.0,
            "high": 1520.0,
            "low": 1475.0,
            "volume": 1000000,
            "change": 20.0,
            "change_percent": 1.35,
            "timestamp": datetime.utcnow()
        }
    
    async def _fetch_historical_data(
        self,
        client: httpx.AsyncClient,
        symbol: str,
        timeframe: str,
        period: str,
        limit: int
    ) -> List[Dict]:
        """Fetch historical OHLCV data"""
        # Placeholder implementation
        data = []
        base_price = 1500.0
        
        for i in range(limit):
            data.append({
                "timestamp": datetime.utcnow() - timedelta(minutes=i*5),
                "open": base_price + (i % 10),
                "high": base_price + (i % 10) + 5,
                "low": base_price + (i % 10) - 5,
                "close": base_price + (i % 10) + 2,
                "volume": 100000 + (i * 1000)
            })
        
        return list(reversed(data))
    
    async def _search_stocks(self, client: httpx.AsyncClient, query: str, limit: int) -> List[Dict]:
        """Search stocks"""
        # Placeholder implementation
        return [
            {"symbol": query.upper(), "name": f"{query.upper()} Company", "exchange": "NSE"}
        ]
    
    async def _scan_market(self, client: httpx.AsyncClient, filters: Dict, limit: int) -> List[Dict]:
        """Scan market with filters"""
        # Placeholder implementation
        return []
    
    async def _fetch_top_gainers(self, client: httpx.AsyncClient, limit: int) -> List[Dict]:
        """Fetch top gainers"""
        # Placeholder implementation
        return []
    
    async def _fetch_top_losers(self, client: httpx.AsyncClient, limit: int) -> List[Dict]:
        """Fetch top losers"""
        # Placeholder implementation
        return []
    
    async def _fetch_most_active(self, client: httpx.AsyncClient, limit: int) -> List[Dict]:
        """Fetch most active stocks"""
        # Placeholder implementation
        return []
