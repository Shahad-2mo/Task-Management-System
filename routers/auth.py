from fastapi import APIRouter, HTTPException, status, Depends
from schemas.models import UserCreate, UserLogin, Token, UserResponse
from utils.auth import hash_password, verify_password, create_access_token
from typing import List
import database as db
import uuid

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    """
    Register a new user account
    
    - username: Unique username (1-20 characters)
    - password: Strong password (8+ chars, 1 upper, 1 lower, 1 number, only dash allowed)
    - email: Valid email address (must be unique)
    - name: Full name (First Last, each 2+ characters)
    - role: User role (admin, manager, or user) - default: user
    
    Public endpoint - No authentication required
    """
    existing_user = db.get_user_by_username(user.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user.username}' already exists"
        )
    
    existing_email = db.get_user_by_email(user.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{user.email}' already exists"
        )
    
    user_id = str(uuid.uuid4())
    hashed_password = hash_password(user.password)
    
    user_data = {
        "username": user.username,
        "password": hashed_password,
        "email": user.email,
        "name": user.name,
        "role": user.role
    }
    
    db.add_user(user_id, user_data)
    
    return UserResponse(
        id=user_id,
        username=user.username,
        email=user.email,
        name=user.name,
        role=user.role
    )


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """
    Login to get access token
    
    - username: Your username
    - password: Your password
    
    Returns: JWT access token (valid for 8 hours)
    
    Public endpoint - No authentication required
    """
    user = db.get_user_by_username(credentials.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user["username"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user={
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    )