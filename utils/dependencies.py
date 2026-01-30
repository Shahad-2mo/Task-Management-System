from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import database as db
from utils.auth import decode_token

security = HTTPBearer()


async def get_current_user(token: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = decode_token(token.credentials)
        username: str = payload.get("sub")
        
        if username is None:
            raise credentials_exception
        
        user = db.get_user_by_username(username)
        if user is None:
            raise credentials_exception
        
        return user
        
    except Exception as e:
        raise credentials_exception


async def get_current_active_manager(current_user: dict = Depends(get_current_user)) -> dict:
    """Require manager or admin role"""
    if current_user["role"] not in ["manager", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager or Admin access required"
        )
    return current_user


async def get_current_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Require admin role"""
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user