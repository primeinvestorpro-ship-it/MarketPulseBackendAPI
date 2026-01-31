"""
Notification Service
Handles push notifications via Firebase Cloud Messaging (FCM)
"""
from firebase_admin import messaging
from typing import List, Optional
import logging

from ..config import settings

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending push notifications to mobile devices"""
    
    async def send_notification(
        self,
        fcm_token: str,
        title: str,
        body: str,
        data: Optional[dict] = None
    ) -> bool:
        """
        Send push notification to a single device
        
        Args:
            fcm_token: Firebase Cloud Messaging token
            title: Notification title
            body: Notification body
            data: Optional data payload
        
        Returns:
            True if successful, False otherwise
        """
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                token=fcm_token,
                android=messaging.AndroidConfig(
                    priority='high',
                    notification=messaging.AndroidNotification(
                        sound='default',
                        channel_id='market_alerts'
                    )
                ),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(
                            sound='default',
                            badge=1
                        )
                    )
                )
            )
            
            response = messaging.send(message)
            logger.info(f"Successfully sent notification: {response}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    async def send_multicast_notification(
        self,
        fcm_tokens: List[str],
        title: str,
        body: str,
        data: Optional[dict] = None
    ) -> dict:
        """
        Send push notification to multiple devices
        
        Args:
            fcm_tokens: List of FCM tokens
            title: Notification title
            body: Notification body
            data: Optional data payload
        
        Returns:
            Dictionary with success and failure counts
        """
        try:
            message = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                tokens=fcm_tokens,
                android=messaging.AndroidConfig(
                    priority='high',
                    notification=messaging.AndroidNotification(
                        sound='default',
                        channel_id='market_alerts'
                    )
                ),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(
                            sound='default',
                            badge=1
                        )
                    )
                )
            )
            
            response = messaging.send_multicast(message)
            
            logger.info(
                f"Multicast notification sent. "
                f"Success: {response.success_count}, "
                f"Failure: {response.failure_count}"
            )
            
            return {
                'success_count': response.success_count,
                'failure_count': response.failure_count
            }
            
        except Exception as e:
            logger.error(f"Error sending multicast notification: {e}")
            return {
                'success_count': 0,
                'failure_count': len(fcm_tokens)
            }
    
    async def send_alert_notification(
        self,
        fcm_token: str,
        symbol: str,
        alert_message: str
    ) -> bool:
        """
        Send alert notification for price/indicator alerts
        """
        return await self.send_notification(
            fcm_token=fcm_token,
            title=f"Alert: {symbol}",
            body=alert_message,
            data={
                'type': 'alert',
                'symbol': symbol
            }
        )
    
    async def send_order_block_notification(
        self,
        fcm_token: str,
        symbol: str,
        block_type: str,
        signal_strength: float
    ) -> bool:
        """
        Send notification for new order block detection
        """
        return await self.send_notification(
            fcm_token=fcm_token,
            title=f"Order Block: {symbol}",
            body=f"{block_type.capitalize()} order block detected (Strength: {signal_strength:.0%})",
            data={
                'type': 'order_block',
                'symbol': symbol,
                'block_type': block_type,
                'signal_strength': str(signal_strength)
            }
        )
    
    async def send_trade_notification(
        self,
        fcm_token: str,
        symbol: str,
        action: str,
        pnl: Optional[float] = None
    ) -> bool:
        """
        Send notification for trade actions (opened, closed, SL/TP hit)
        """
        if pnl is not None:
            body = f"Trade {action}: {symbol} (P&L: ${pnl:+.2f})"
        else:
            body = f"Trade {action}: {symbol}"
        
        return await self.send_notification(
            fcm_token=fcm_token,
            title="Trade Update",
            body=body,
            data={
                'type': 'trade',
                'symbol': symbol,
                'action': action,
                'pnl': str(pnl) if pnl is not None else None
            }
        )
