from fastapi import APIRouter, HTTPException, status, Depends
from utils.dependencies import get_current_admin
import database as db
from datetime import datetime

router = APIRouter(
    prefix="/admin",
    tags=["Admin Panel"]
)


@router.get("/stats")
async def get_system_statistics(current_user: dict = Depends(get_current_admin)):
    """
    Get system statistics (Admin only)
    
    Returns:
    - Total users by role
    - Total tasks by priority
    - Tasks per user
    - Overdue tasks count
    
    Authentication required - Admin role only
    """
    users = db.get_users()
    tasks = db.get_tasks()
    
    total_users = len(users)
    users_by_role = {"admin": 0, "manager": 0, "user": 0}
    
    for user in users:
        users_by_role[user["role"]] += 1
    
    total_tasks = len(tasks)
    tasks_by_priority = {"low": 0, "medium": 0, "high": 0}
    tasks_per_user = {}
    overdue_tasks = 0
    
    today = datetime.now().date()
    
    for task in tasks:
        tasks_by_priority[task["priority"]] += 1
        
        assigned_to = task["assigned_to"]
        if assigned_to not in tasks_per_user:
            tasks_per_user[assigned_to] = 0
        tasks_per_user[assigned_to] += 1
        
        task_due_date = datetime.fromisoformat(task["due_date"]).date()
        if task_due_date < today:
            overdue_tasks += 1
    
    return {
        "users": {
            "total": total_users,
            "by_role": users_by_role
        },
        "tasks": {
            "total": total_tasks,
            "by_priority": tasks_by_priority,
            "overdue": overdue_tasks,
            "tasks_per_user": tasks_per_user
        },
        "generated_at": datetime.now().isoformat()
    }