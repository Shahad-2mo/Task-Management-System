# Task Management System API

A production-ready RESTful API backend for task management with JWT authentication and role-based access control, built with FastAPI.

## Features

- **User Management**: Register, login, and profile management with three role types (Admin, Manager, User)
- **JWT Authentication**: Secure token-based authentication with 8-hour token expiry
- **Role-Based Access Control**: Different permissions for Admin, Manager, and User roles
- **Task Management**: Create, read, update, and delete tasks with assignment capabilities
- **Data Validation**: Strong validation rules for passwords, emails, names, and task fields
- **Dashboard**: Personal dashboard showing assigned and created tasks
- **Admin Panel**: System statistics and user management for administrators
- **SQLite Database**: Local database with proper schema and relationships

## Project Structure
```
.
├── README.md
├── main.py
├── database.py
├── task_management.db
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── images/
│   ├── access-forbidden.png
│   ├── admin-stats.png
│   ├── authorization-modal.png
│   ├── invalid-priority.png
│   ├── invalid-role.png
│   ├── invalid-title.png
│   ├── successful-login.png
│   └── successful-post.png
├── routers/
│   ├── __init__.py
│   ├── auth.py
│   ├── profile.py
│   ├── users.py
│   ├── tasks.py
│   └── admin.py
├── schemas/
│   ├── __init__.py
│   └── models.py
└── utils/
    ├── __init__.py
    ├── auth.py
    └── dependencies.py
```

## Setup

### Prerequisites
- Python 3.12+

### Installation

1. **Clone the repository:**
```bash
   git clone https://github.com/Shahad-2mo/Task-Management-System.git
   cd Task-Management-System
```

2. **Create virtual environment:**
```bash
   uv venv
```

3. **Activate virtual environment:**
   
**Mac/Linux:**
```bash
   source .venv/bin/activate
```
   

**Windows:**
```bash
   .venv\Scripts\Activate.ps1
```

4. **Install dependencies:**

```bash
   uv sync
```

## How to Run

### Start the server:
```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

### Access the interactive documentation:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Public Endpoints (No Authentication Required)

#### Authentication
```http
POST /auth/register     # Register new user account
POST /auth/login        # Login and get JWT token
```

### Protected Endpoints (Authentication Required)

#### Profile & Dashboard
```http
GET  /profile          # Get current user profile
PUT  /profile          # Update current user profile
GET  /dashboard        # Get user's tasks (assigned + created)
```

#### User Management
```http
GET    /users              # Get all users (Manager/Admin)
GET    /users/{user_id}    # Get user by ID (Manager/Admin)
POST   /users              # Create new user (Admin only)
PUT    /users/{user_id}    # Update user (Admin only)
DELETE /users/{user_id}    # Delete user (Admin only)
```

#### Task Management
```http
GET    /tasks              # Get all tasks (filtered by role)
GET    /tasks/{task_id}    # Get task by ID
POST   /tasks              # Create new task
PUT    /tasks/{task_id}    # Update task
DELETE /tasks/{task_id}    # Delete task
```

#### Admin Panel
```http
GET /admin/stats          # Get system statistics (Admin only)
```

## User Roles & Permissions

### User Role
- View own profile and dashboard
- Create tasks for themselves only
- Update/delete own tasks only
- View only own tasks

### Manager Role
- All User permissions
- View all users (username, name, email for task assignment)
- Create tasks for any user
- Update/delete all tasks
- Cannot assign tasks to admins or other managers

### Admin Role
- View all users with full details
- Create/update/delete users
- View/update/delete all tasks
- Cannot create tasks (system management only)
- View system statistics

## Testing

### 1. Validation Tests

#### Successful POST Request
Creating a task with valid data that passes all `@field_validator` checks:

![Successful Task Creation](images/successful-post.png)

---

### 2. Error Handling Tests

#### Test 1: Invalid Priority
Attempting to create a task with an unsupported priority value:

![Invalid Priority Error](images/invalid-priority.png)

---

#### Test 2: Invalid Role
Attempting to register with an unsupported role:

![Invalid Role Error](images/invalid-role.png)

---

#### Test 3: Title Not Uppercase
Attempting to create a task with lowercase title:

![Title Validation Error](images/invalid-title.png)

---

##  Example Inputs/Outputs

### 1. Successful Login
Login with valid credentials to receive JWT access token:

![Successful Login](images/successful-login.png)

---

### 2. Authorization Setup
Using the JWT token to access protected endpoints:

![Authorization Modal](images/authorization-modal.png)

---

### 3. Admin Panel Statistics
Accessing system statistics (Admin role only):

![Admin Statistics](images/admin-stats.png)

---

### 4. Role-Based Access Control
Attempting to access admin/manager endpoints without proper permissions:

![Access Forbidden](images/access-forbidden.png)

---

## Troubleshooting

### Database Issues:
```bash
# Reset database
rm task_management.db
uvicorn main:app --reload
```

### Port Already in Use:
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Import Errors:
```bash
# Ensure you're in the project root
pwd

# Verify virtual environment is activated
which python
```