from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional, Annotated
from datetime import date, datetime
import re


class Profile(BaseModel):
    """User profile containing contact and role information"""
    email: Annotated[str, Field(description="User email address")]
    name: Annotated[str, Field(min_length=1, description="User full name")]
    username: Annotated[str, Field(min_length=1, description="Unique username")]
    role: Literal["admin", "manager", "user"]


class UserCreate(BaseModel):
    """Model for creating a new user"""
    username: Annotated[str, Field(min_length=1, max_length=20, description="Unique username (1-20 characters)")]
    password: Annotated[str, Field(min_length=8, description="Password (8+ chars, 1 upper, 1 lower, 1 number, only dash allowed)")]
    email: Annotated[str, Field(description="Valid email address (gmail.com, yahoo.com, outlook.com, hotmail.com, icloud.com)")]
    name: Annotated[str, Field(min_length=5, description="Full name: First and Last (e.g., Sara Ahmed)")]
    role: Literal["admin", "manager", "user"] = "user"

    @field_validator('username')
    @classmethod
    def username_not_empty(cls, v: str) -> str:
        """Validate username is not empty"""
        if not v or not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip()

    @field_validator('password')
    @classmethod
    def password_must_be_strong(cls, v: str) -> str:
        """Validate password: 8+ chars, 1 upper, 1 lower, 1 number, only dash allowed"""
        if not v or not v.strip():
            raise ValueError('Password cannot be empty')
        
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one number')
        
        allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-')
        if not all(c in allowed_chars for c in v):
            raise ValueError('Password can only contain letters, numbers, and dash (-)')
        
        return v

    @field_validator('email')
    @classmethod
    def email_must_be_valid(cls, v: str) -> str:
        """Validate email format - only accept major email providers"""
        if not v or not v.strip():
            raise ValueError('Email cannot be empty')
        
        v = v.strip().lower()
        
        # Must contain @ and have parts before and after
        if '@' not in v:
            raise ValueError('Email must contain @ symbol')
        
        parts = v.split('@')
        if len(parts) != 2:
            raise ValueError('Email must have exactly one @ symbol')
        
        username, domain = parts
        
        # Username must exist (at least 1 character)
        if not username or len(username) < 1:
            raise ValueError('Email must have a username before @')
        
        # ONLY these 5 email providers are supported
        supported_domains = [
            'gmail.com',
            'yahoo.com',
            'outlook.com',
            'hotmail.com',
            'icloud.com'
        ]
        
        # Check if domain is in supported list
        if domain not in supported_domains:
            raise ValueError(
                f'Email domain "{domain}" is not supported. '
                f'Supported email providers: gmail.com, yahoo.com, outlook.com, hotmail.com, icloud.com'
            )
        
        return v
    
    @field_validator('name')
    @classmethod
    def name_must_be_full_name(cls, v: str) -> str:
        """Validate full name (First Last, each minimum 2 characters)"""
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        
        name_parts = v.strip().split()
        
        if len(name_parts) < 2:
            raise ValueError('Name must include first and last name (e.g., Sara Ahmed)')
        
        for part in name_parts:
            if len(part) < 2:
                raise ValueError('Each name must be at least 2 characters (e.g., Sara Ahmed, not S Ahmed)')
        
        return v.strip()


class UserLogin(BaseModel):
    """Model for user login"""
    username: Annotated[str, Field(description="Username")]
    password: Annotated[str, Field(description="Password")]


class Token(BaseModel):
    """Model for JWT token response"""
    access_token: str
    token_type: str
    user: dict


class UserPublic(BaseModel):
    """Model for public user info (for managers to view)"""
    id: str
    username: str
    name: str
    email: str


class TaskCreate(BaseModel):
    """Model for creating a new task"""
    title: Annotated[str, Field(min_length=1, description="Task title (must be ALL CAPITAL LETTERS)")]
    description: Annotated[str, Field(min_length=10, description="Task description (minimum 10 characters)")]
    priority: Literal["low", "medium", "high"] = Field(description="Task priority: low, medium, or high")
    due_date: Annotated[date, Field(description="Task due date (cannot be in the past)")]
    assigned_to: Annotated[str, Field(description="Username to assign task to (required)")]

    @field_validator('title')
    @classmethod
    def title_must_be_uppercase(cls, v: str) -> str:
        """Validate title is ALL CAPITAL LETTERS"""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        if not v.isupper():
            raise ValueError('Title must be ALL CAPITAL LETTERS')
        return v.strip()

    @field_validator('description')
    @classmethod
    def description_not_empty(cls, v: str) -> str:
        """Validate description is at least 10 characters"""
        if not v or not v.strip():
            raise ValueError('Description cannot be empty')
        if len(v.strip()) < 10:
            raise ValueError('Description must be at least 10 characters')
        return v.strip()

    @field_validator('due_date')
    @classmethod
    def date_not_in_past(cls, v: date) -> date:
        """Validate due date is not in the past"""
        today = datetime.now().date()
        if v < today:
            raise ValueError('Due date cannot be in the past')
        return v
    
    @field_validator('assigned_to')
    @classmethod
    def assigned_to_not_empty(cls, v: str) -> str:
        """Validate assigned_to is not empty"""
        if not v or not v.strip():
            raise ValueError('Assigned to cannot be empty')
        return v.strip()


class TaskUpdate(BaseModel):
    """Model for updating an existing task"""
    title: Optional[Annotated[str, Field(min_length=1, description="Task title (ALL CAPITALS)")]] = None
    description: Optional[Annotated[str, Field(min_length=10, description="Task description (min 10 chars)")]] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    due_date: Optional[date] = None
    assigned_to: Optional[str] = None

    @field_validator('title')
    @classmethod
    def title_must_be_uppercase(cls, v: Optional[str]) -> Optional[str]:
        """Validate title is ALL CAPITAL LETTERS"""
        if v is not None:
            if not v.strip():
                raise ValueError('Title cannot be empty')
            if not v.isupper():
                raise ValueError('Title must be ALL CAPITAL LETTERS')
            return v.strip()
        return v

    @field_validator('description')
    @classmethod
    def description_not_empty(cls, v: Optional[str]) -> Optional[str]:
        """Validate description is at least 10 characters"""
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Description cannot be empty')
            if len(v.strip()) < 10:
                raise ValueError('Description must be at least 10 characters')
        return v.strip() if v else None

    @field_validator('due_date')
    @classmethod
    def date_not_in_past(cls, v: Optional[date]) -> Optional[date]:
        """Validate due date is not in the past"""
        if v is not None:
            today = datetime.now().date()
            if v < today:
                raise ValueError('Due date cannot be in the past')
        return v


class UserResponse(BaseModel):
    """Model for user response (without password)"""
    id: str
    username: str
    email: str
    name: str
    role: str


class TaskResponse(BaseModel):
    """Model for task response"""
    id: str
    title: str
    description: str
    priority: str
    due_date: date
    created_by: str
    assigned_to: str
    created_at: str
    last_updated_at: Optional[str] = None