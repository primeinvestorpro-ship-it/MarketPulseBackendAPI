"""
Alert Management API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import User, Alert, AlertType
from ..api.auth import get_current_user

router = APIRouter()


class CreateAlertRequest(BaseModel):
    """Request to create a new alert"""
    symbol: str
    alert_type: AlertType
    condition: str  # "above", "below", "crosses"
    target_value: float
    message: Optional[str] = None


class AlertResponse(BaseModel):
    """Alert response"""
    id: int
    symbol: str
    alert_type: AlertType
    condition: str
    target_value: float
    is_active: bool
    triggered_at: Optional[datetime]
    message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[AlertResponse])
async def get_alerts(
    is_active: Optional[bool] = None,
    symbol: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's alerts
    
    - **is_active**: Filter by active status
    - **symbol**: Filter by symbol
    """
    query = db.query(Alert).filter(Alert.user_id == current_user.id)
    
    if is_active is not None:
        query = query.filter(Alert.is_active == is_active)
    
    if symbol:
        query = query.filter(Alert.symbol == symbol)
    
    alerts = query.order_by(Alert.created_at.desc()).all()
    
    return alerts


@router.post("", response_model=AlertResponse)
async def create_alert(
    request: CreateAlertRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new alert
    
    Alert will trigger when condition is met
    """
    try:
        alert = Alert(
            user_id=current_user.id,
            symbol=request.symbol,
            alert_type=request.alert_type,
            condition=request.condition,
            target_value=request.target_value,
            message=request.message,
            is_active=True
        )
        
        db.add(alert)
        db.commit()
        db.refresh(alert)
        
        return alert
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{alert_id}/toggle")
async def toggle_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Toggle alert active status
    """
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_active = not alert.is_active
    db.commit()
    
    return {"message": f"Alert {'activated' if alert.is_active else 'deactivated'}"}


@router.delete("/{alert_id}")
async def delete_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete an alert
    """
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    db.delete(alert)
    db.commit()
    
    return {"message": "Alert deleted successfully"}
