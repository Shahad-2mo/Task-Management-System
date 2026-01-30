from fastapi import FastAPI
from routers import auth, profile, users, tasks, admin
import database as db

db.initialize_db()

app = FastAPI(
    title="Task Management System API",
    description="""
    A RESTful API backend for task management with JWT authentication and role-based access control.
    
    ## Authentication
    
    ### Public Endpoints (No authentication required):
    - POST /auth/register - Create new account
    - POST /auth/login - Login and get JWT token
    
    ### Protected Endpoints (Authentication required):
    All other endpoints require a valid JWT token in Authorization header:
```
    Authorization: Bearer <your_token_here>
```
    
    ## User Roles
    
    ### User:
    - View own profile and dashboard
    - Create tasks for themselves only
    - Update/delete own tasks only
    
    ### Manager:
    - All User permissions
    - View all users (username, name, email)
    - Create tasks for any user
    - Update/delete all tasks
    - Cannot assign tasks to admins or other managers
    
    ### Admin:
    - View all users (full details)
    - Create/update/delete users
    - View/update/delete all tasks
    - Cannot create tasks (system management only)
    - View system statistics
    
    ## Features
    
    - User Management: Register, login, profile management
    - Task Management: Create, read, update, delete tasks
    - Role-Based Access: Different permissions for each role
    - Task Assignment: Assign tasks with business rules
    - Dashboard: View your assigned tasks
    - Admin Panel: System statistics and user management
    
    ## Password Requirements
    
    - Minimum 8 characters
    - At least 1 uppercase letter (A-Z)
    - At least 1 lowercase letter (a-z)
    - At least 1 number (0-9)
    - Only dash (-) allowed as special character
    - Example: Password-123
    
    ## Email Requirements
    
    - Valid email format: username@domain.extension
    - Extension must be 2+ characters and recognized
    - Examples: user@gmail.com, admin@company.org
    
    ## Validation Rules
    
    ### Users:
    - Username: 1-20 characters
    - Name: Full name (First Last, each 2+ characters)
    - Email: Must be unique and valid format
    - Password: Strong password (see requirements above)
    
    ### Tasks:
    - Title: Must be ALL CAPITAL LETTERS
    - Description: Minimum 10 characters
    - Due Date: Cannot be in the past
    - Priority: low, medium, or high
    - Assigned to: Must be valid username
    
    ## Getting Started
    
    1. Register: POST /auth/register
    2. Login: POST /auth/login (get JWT token)
    3. Use Token: Add to Authorization header: Bearer <token>
    4. Access Protected Routes: /profile, /dashboard, /tasks, etc.
    """,
    version="3.0.0"
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(users.router)
app.include_router(tasks.router)
app.include_router(admin.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API Information"""
    return {
        "message": "Welcome to Task Management System API v3.0",
        "version": "3.0.0",
        "authentication": "JWT Bearer Token",
        "database": "SQLite",
        "documentation": "/docs",
        "endpoints": {
            "auth": {
                "register": "POST /auth/register",
                "login": "POST /auth/login"
            },
            "profile": {
                "view": "GET /profile",
                "update": "PUT /profile",
                "dashboard": "GET /dashboard"
            },
            "users": "GET /users (Manager/Admin)",
            "tasks": "GET /tasks",
            "admin": "GET /admin/stats (Admin only)"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "SQLite",
        "version": "3.0.0",
        "authentication": "JWT (8 hours expiry)"
    }