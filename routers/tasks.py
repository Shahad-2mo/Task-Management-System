from fastapi import APIRouter, HTTPException, status, Query, Depends
from schemas.models import TaskCreate, TaskResponse, TaskUpdate
from typing import List, Optional
from utils.dependencies import get_current_user
import database as db
import uuid
from datetime import datetime

router = APIRouter(
    prefix="/tasks",
    tags=["Task Management"]
)


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user)):
    """
    Create a new task
    
    - title: Task title (must be ALL CAPITAL LETTERS)
    - description: Task description (minimum 10 characters)
    - priority: Task priority (low, medium, high)
    - due_date: Task due date (cannot be in the past)
    - assigned_to: Username to assign task to (required)
    
    Business Rules:
    - Admins cannot create tasks
    - Managers can assign to users or themselves (NOT to admins or other managers)
    - Users can only create tasks for themselves
    
    Authentication required
    """
    if current_user["role"] == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admins cannot create tasks. Only managers and users can create tasks."
        )
    
    assigned_user = db.get_user_by_username(task.assigned_to)
    if not assigned_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User '{task.assigned_to}' not found. Cannot assign task."
        )
    
    if current_user["role"] == "manager":
        if assigned_user["role"] in ["admin", "manager"]:
            if assigned_user["username"] != current_user["username"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Managers can only assign tasks to users or themselves, not to admins or other managers"
                )
    
    if current_user["role"] == "user":
        if task.assigned_to != current_user["username"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Users can only create tasks for themselves"
            )
    
    task_id = str(uuid.uuid4())
    
    task_data = {
        "title": task.title,
        "description": task.description,
        "priority": task.priority,
        "due_date": task.due_date.isoformat(),
        "created_by": current_user["username"],
        "assigned_to": task.assigned_to,
        "created_at": datetime.now().isoformat()
    }
    
    db.add_task(task_id, task_data)
    
    return TaskResponse(
        id=task_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        due_date=task.due_date,
        created_by=current_user["username"],
        assigned_to=task.assigned_to,
        created_at=task_data["created_at"],
        last_updated_at=None
    )


@router.get("/", response_model=List[TaskResponse])
async def get_all_tasks(
    priority: Optional[str] = Query(None, description="Filter by priority: low, medium, high"),
    assigned_to: Optional[str] = Query(None, description="Filter by assigned username"),
    created_by: Optional[str] = Query(None, description="Filter by creator username"),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all tasks
    
    - User role: See only own tasks (created by or assigned to)
    - Manager/Admin role: See all tasks
    
    Optional filters:
    - priority: Filter by priority
    - assigned_to: Filter by assigned username
    - created_by: Filter by creator username
    
    Authentication required
    """
    tasks = db.get_tasks()
    task_list = []
    
    for task_data in tasks:
        if current_user["role"] == "user":
            if (task_data["created_by"] != current_user["username"] and 
                task_data["assigned_to"] != current_user["username"]):
                continue
        
        if priority and task_data.get("priority") != priority:
            continue
        if assigned_to and task_data.get("assigned_to") != assigned_to:
            continue
        if created_by and task_data.get("created_by") != created_by:
            continue
        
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


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_by_id(task_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get a specific task by ID (shows current values for updating)
    
    - User role: Can only view own tasks
    - Manager/Admin role: Can view all tasks
    
    Authentication required
    """
    task_data = db.get_task(task_id)
    
    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    
    if current_user["role"] == "user":
        if (task_data["created_by"] != current_user["username"] and 
            task_data["assigned_to"] != current_user["username"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to view this task"
            )
    
    return TaskResponse(
        id=task_data["id"],
        title=task_data["title"],
        description=task_data["description"],
        priority=task_data["priority"],
        due_date=task_data["due_date"],
        created_by=task_data["created_by"],
        assigned_to=task_data["assigned_to"],
        created_at=task_data["created_at"],
        last_updated_at=task_data.get("last_updated_at")
    )


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_update: TaskUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing task
    
    - User role: Can only update own tasks
    - Manager/Admin role: Can update all tasks
    
    Authentication required
    """
    existing_task = db.get_task(task_id)
    if not existing_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    
    if current_user["role"] == "user":
        if (existing_task["created_by"] != current_user["username"] and 
            existing_task["assigned_to"] != current_user["username"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to update this task"
            )
    
    if task_update.assigned_to is not None:
        if task_update.assigned_to:
            assigned_user = db.get_user_by_username(task_update.assigned_to)
            if not assigned_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User '{task_update.assigned_to}' not found. Cannot assign task."
                )
            
            if current_user["role"] == "manager":
                if assigned_user["role"] in ["admin", "manager"]:
                    if assigned_user["username"] != current_user["username"]:
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail="Managers can only assign tasks to users or themselves"
                        )
            
            if current_user["role"] == "user":
                if task_update.assigned_to != current_user["username"]:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Users can only assign tasks to themselves"
                    )
    
    update_data = {}
    has_changes = False
    
    if task_update.title is not None and task_update.title != existing_task["title"]:
        update_data["title"] = task_update.title
        has_changes = True
    if task_update.description is not None and task_update.description != existing_task["description"]:
        update_data["description"] = task_update.description
        has_changes = True
    if task_update.priority is not None and task_update.priority != existing_task["priority"]:
        update_data["priority"] = task_update.priority
        has_changes = True
    if task_update.due_date is not None and task_update.due_date.isoformat() != existing_task["due_date"]:
        update_data["due_date"] = task_update.due_date.isoformat()
        has_changes = True
    if task_update.assigned_to is not None and task_update.assigned_to != existing_task["assigned_to"]:
        update_data["assigned_to"] = task_update.assigned_to
        has_changes = True
    
    if not has_changes:
        return TaskResponse(
            id=existing_task["id"],
            title=existing_task["title"],
            description=existing_task["description"],
            priority=existing_task["priority"],
            due_date=existing_task["due_date"],
            created_by=existing_task["created_by"],
            assigned_to=existing_task["assigned_to"],
            created_at=existing_task["created_at"],
            last_updated_at=existing_task.get("last_updated_at")
        )
    
    db.update_task(task_id, update_data)
    updated_task = db.get_task(task_id)
    
    return TaskResponse(
        id=updated_task["id"],
        title=updated_task["title"],
        description=updated_task["description"],
        priority=updated_task["priority"],
        due_date=updated_task["due_date"],
        created_by=updated_task["created_by"],
        assigned_to=updated_task["assigned_to"],
        created_at=updated_task["created_at"],
        last_updated_at=updated_task.get("last_updated_at")
    )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, current_user: dict = Depends(get_current_user)):
    """
    Delete a task
    
    - User role: Can only delete own tasks
    - Manager/Admin role: Can delete all tasks
    
    Authentication required
    """
    task_data = db.get_task(task_id)
    if not task_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id '{task_id}' not found"
        )
    
    if current_user["role"] == "user":
        if (task_data["created_by"] != current_user["username"] and 
            task_data["assigned_to"] != current_user["username"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to delete this task"
            )
    
    db.delete_task(task_id)
    return None