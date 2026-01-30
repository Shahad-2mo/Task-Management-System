from fastapi import APIRouter, HTTPException, status, Depends
from schemas.models import UserResponse, TaskResponse
from utils.dependencies import get_current_user
from typing import List
import database as db
import re

router = APIRouter(
    prefix="",
    tags=["Profile & Dashboard"]
)


@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user: dict = Depends(get_current_user)):
    """
    Get current user profile
    
    Authentication required - Include Bearer token in Authorization header
    """
    return UserResponse(
        id=current_user["id"],
        username=current_user["username"],
        email=current_user["email"],
        name=current_user["name"],
        role=current_user["role"]
    )


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    name: str = None,
    email: str = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Update current user profile
    
    - name: Update full name (optional)
    - email: Update email address (optional)
    
    Note: Cannot update username, password, or role through this endpoint
    
    Authentication required
    """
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
        
        # Check if email is already taken
        existing_email = db.get_user_by_email(email)
        if existing_email and existing_email["id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{email}' is already in use"
            )
        update_data["email"] = email
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    db.update_user(current_user["id"], update_data)
    updated_user = db.get_user(current_user["id"])
    
    return UserResponse(
        id=updated_user["id"],
        username=updated_user["username"],
        email=updated_user["email"],
        name=updated_user["name"],
        role=updated_user["role"]
    )


@router.get("/dashboard", response_model=List[TaskResponse])
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    """
    Get user dashboard - all tasks assigned to or created by current user
    
    Authentication required
    
    Returns:
    - All tasks assigned to you
    - All tasks created by you
    """
    tasks = db.get_tasks_by_user(current_user["username"])
    
    task_list = []
    for task_data in tasks:
        task_list.append(TaskResponse(
            id=task_data["id"],
            title=task_data["title"],
            description=task_data["description"],
            priority=task_data["priority"],
            due_date=task_data["due_date"],
            created_by=task_data["created_by"],
            assigned_to=task_data["assigned_to"],
            created_at=task_data["created_at"],
            last_updated_at=task_data.get("last_updated_at")
        ))
    
    return task_list