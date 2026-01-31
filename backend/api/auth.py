"""
Authentication API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from firebase_admin import auth as firebase_auth
from datetime import datetime

from ..database import get_db
from ..models import User
from ..config import settings

router = APIRouter()
security = HTTPBearer()


class FirebaseTokenRequest(BaseModel):
    """Firebase token verification request"""
    token: str


class UserResponse(BaseModel):
    """User response model"""
    id: int
    firebase_uid: str
    email: str
    display_name: str | None
    photo_url: str | None
    paper_balance: float
    created_at: datetime
    
    class Config:
        from_attributes = True


async def verify_firebase_token(token: str) -> dict:
    """Verify Firebase ID token"""
    try:
        decoded_token = firebase_auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    payload = await verify_firebase_token(token)
    
    # Get or create user
    user = db.query(User).filter(User.firebase_uid == payload['uid']).first()
    
    if not user:
        # Create new user
        user = User(
            firebase_uid=payload['uid'],
            email=payload.get('email', ''),
            display_name=payload.get('name'),
            photo_url=payload.get('picture'),
            paper_balance=settings.INITIAL_PAPER_BALANCE
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    return user


@router.post("/firebase/token", response_model=UserResponse)
async def verify_token(
    request: FirebaseTokenRequest,
    db: Session = Depends(get_db)
):
    """
    Verify Firebase token and return user info
    """
    payload = await verify_firebase_token(request.token)
    
    # Get or create user
    user = db.query(User).filter(User.firebase_uid == payload['uid']).first()
    
    if not user:
        user = User(
            firebase_uid=payload['uid'],
            email=payload.get('email', ''),
            display_name=payload.get('name'),
            photo_url=payload.get('picture'),
            paper_balance=settings.INITIAL_PAPER_BALANCE
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    return user


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user information
    """
    return current_user


@router.put("/fcm-token")
async def update_fcm_token(
    fcm_token: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user's FCM token for push notifications
    """
    current_user.fcm_token = fcm_token
    db.commit()
    
    return {"message": "FCM token updated successfully"}
