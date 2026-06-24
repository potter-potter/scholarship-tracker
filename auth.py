from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from models import User
import os

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")


def get_current_user(request: Request, db: Session):
    """Get current user from session cookie"""
    user_email = request.cookies.get("user_email")
    if not user_email:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user


def login_user(email: str, db: Session):
    """Login or create user by email"""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(email=email)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
