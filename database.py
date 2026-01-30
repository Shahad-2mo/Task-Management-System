import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime

DB_FILE = "task_management.db"


def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Initialize SQLite database with tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'manager', 'user')),
            created_at TEXT NOT NULL
        )
    """)
    
    # Create tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL CHECK(priority IN ('low', 'medium', 'high')),
            due_date TEXT NOT NULL,
            created_by TEXT NOT NULL,
            assigned_to TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_updated_at TEXT,
            FOREIGN KEY (created_by) REFERENCES users(username),
            FOREIGN KEY (assigned_to) REFERENCES users(username)
        )
    """)
    
    conn.commit()
    conn.close()


def get_users() -> List[Dict[str, Any]]:
    """Get all users from database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    conn.close()
    
    users = []
    for row in rows:
        users.append(dict(row))
    return users


def get_user(user_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific user by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Get a user by username"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get a user by email"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def add_user(user_id: str, user_data: Dict[str, Any]):
    """Add a new user to database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO users (id, username, password, email, name, role, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        user_data["username"],
        user_data["password"],
        user_data["email"],
        user_data["name"],
        user_data["role"],
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()


def update_user(user_id: str, user_data: Dict[str, Any]) -> bool:
    """Update an existing user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    fields = []
    values = []
    
    for key, value in user_data.items():
        fields.append(f"{key} = ?")
        values.append(value)
    
    if not fields:
        conn.close()
        return False
    
    values.append(user_id)
    query = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
    
    cursor.execute(query, values)
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    
    return rows_affected > 0


def delete_user(user_id: str) -> bool:
    """Delete a user from database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    
    return rows_affected > 0


def get_tasks() -> List[Dict[str, Any]]:
    """Get all tasks from database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")
    rows = cursor.fetchall()
    conn.close()
    
    tasks = []
    for row in rows:
        tasks.append(dict(row))
    return tasks


def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific task by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def add_task(task_id: str, task_data: Dict[str, Any]):
    """Add a new task to database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO tasks (id, title, description, priority, due_date, created_by, assigned_to, created_at, last_updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        task_id,
        task_data["title"],
        task_data["description"],
        task_data["priority"],
        task_data["due_date"],
        task_data["created_by"],
        task_data["assigned_to"],
        task_data["created_at"],
        None
    ))
    
    conn.commit()
    conn.close()


def update_task(task_id: str, task_data: Dict[str, Any]) -> bool:
    """Update an existing task"""
    conn = get_connection()
    cursor = conn.cursor()
    
    task_data["last_updated_at"] = datetime.now().isoformat()
    
    fields = []
    values = []
    
    for key, value in task_data.items():
        fields.append(f"{key} = ?")
        values.append(value)
    
    if not fields:
        conn.close()
        return False
    
    values.append(task_id)
    query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"
    
    cursor.execute(query, values)
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    
    return rows_affected > 0


def delete_task(task_id: str) -> bool:
    """Delete a task from database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    
    return rows_affected > 0


def get_tasks_by_user(username: str) -> List[Dict[str, Any]]:
    """Get all tasks created by or assigned to a user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM tasks 
        WHERE created_by = ? OR assigned_to = ?
    """, (username, username))
    rows = cursor.fetchall()
    conn.close()
    
    tasks = []
    for row in rows:
        tasks.append(dict(row))
    return tasks