from fastapi import APIRouter, HTTPException, status, Depends
from schemas.models import UserCreate, UserResponse, UserPublic
from typing import List
from utils.dependencies import get_current_user, get_current_active_manager, get_current_admin
from utils.auth import hash_password
import database as db
import uuid

router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)


@router.get("/", response_model=List[UserPublic])
async def get_all_users(current_user: dict = Depends(get_current_active_manager)):
    """
    Get all users
    
    Manager access: Returns username, name, email only (for task assignment)
    Admin access: Returns full user details
    
    Authentication required - Manager or Admin role
    """
    users = db.get_users()
    user_list = []
    
    for user_data in users:
        if current_user["role"] == "manager":
            user_list.append(UserPublic(
                id=user_data["id"],
                username=user_data["username"],
                name=user_data["name"],
                email=user_data["email"]
            ))
        else:
            user_list.append(UserResponse(
                id=user_data["id"],
                username=user_data["username"],
                email=user_data["email"],
                name=user_data["name"],
                role=user_data["role"]
            ))
    
    return user_list


@router.get("/{user_id}")
async def get_user_by_id(user_id: str, current_user: dict = Depends(get_current_active_manager)):
    """
    Get user by ID
    
    Manager access: Returns username, name, email only
    Admin access: Returns full user details
    
    Authentication required - Manager or Admin role
    """
    user_data = db.get_user(user_id)
    
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id '{user_id}' not found"
        )
    
    if current_user["role"] == "manager":
        return UserPublic(
            id=user_data["id"],
            username=user_data["username"],
            name=user_data["name"],
            email=user_data["email"]
        )
    else:
        return UserResponse(
            id=user_data["id"],
            username=user_data["username"],
            email=user_data["email"],
            name=user_data["name"],
            role=user_data["role"]
        )


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, current_user: dict = Depends(get_current_admin)):
    """
    Create a new user (Admin only)
    
    - username: Unique username (1-20 characters)
    - password: Strong password (8+ chars, 1 upper, 1 lower, 1 number, only dash allowed)
    - email: Valid email address (must be unique)
    - name: Full name (First Last, each 2+ characters)
    - role: User role (admin, manager, or user)
    
    Authentication required - Admin role only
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


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    name: str = None,
    email: str = None,
    role: str = None,
    current_user: dict = Depends(get_current_admin)
):
    """
    Update user (Admin only)
    
    - name: Update full name (optional)
    - email: Update email (optional)
    - role: Update role (optional)
    
    Authentication required - Admin role only
    """
    user_data = db.get_user(user_id)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id '{user_id}' not found"
        )
    
    update_data = {}
    
    if name:
        # Validate name: First Last, each 2+ characters
        name = name.strip()
        name_parts = name.split()
        if len(name_parts) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Name must include first and last name (e.g., Sara Ahmed)"
            )
        for part in name_parts:
            if len(part) < 2:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Each name must be at least 2 characters (e.g., Sara Ahmed, not S Ahmed)"
                )
        update_data["name"] = name
    
    if email:
        # Validate email: Only 5 supported domains
        email = email.strip().lower()
        
        if '@' not in email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email must contain @ symbol"
            )
        
        parts = email.split('@')
        if len(parts) != 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email must have exactly one @ symbol"
            )
        
        username_part, domain = parts
        
        if not username_part or len(username_part) < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email must have a username before @"
            )
        
        supported_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'icloud.com']
        
        if domain not in supported_domains:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Email domain "{domain}" is not supported. Supported email providers: gmail.com, yahoo.com, outlook.com, hotmail.com, icloud.com'
            )
        
        # Check if email is taken
        existing_email = db.get_user_by_email(email)
        if existing_email and existing_email["id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{email}' is already in use"
            )
        update_data["email"] = email
    
    if role:
        if role not in ["admin", "manager", "user"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role must be admin, manager, or user"
            )
        update_data["role"] = role
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    db.update_user(user_id, update_data)
    updated_user = db.get_user(user_id)
    
    return UserResponse(
        id=updated_user["id"],
        username=updated_user["username"],
        email=updated_user["email"],
        name=updated_user["name"],
        role=updated_user["role"]
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, current_user: dict = Depends(get_current_admin)):
    """
    Delete user (Admin only)
    
    Authentication required - Admin role only
    """
    user_data = db.get_user(user_id)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id '{user_id}' not found"
        )
    
    if user_id == current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    db.delete_user(user_id)
    return None