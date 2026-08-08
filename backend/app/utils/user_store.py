import json
from pathlib import Path
from typing import List, Optional
from app.config import USER_DATA_FILE
from app.models.user import UserInDB
from app.utils.logger import logger

def load_users() -> List[UserInDB]:
    """Load all users from user.json."""
    if not USER_DATA_FILE.exists():
        USER_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
        return []
    
    try:
        with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            raw_users = json.loads(content)
            return [UserInDB(**user) for user in raw_users]
    except Exception as e:
        logger.error(f"Error loading user data from {USER_DATA_FILE}: {str(e)}")
        return []

def save_users(users: List[UserInDB]) -> bool:
    """Save user list to user.json."""
    try:
        USER_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        raw_users = [user.model_dump() for user in users]
        with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(raw_users, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving user data to {USER_DATA_FILE}: {str(e)}")
        return False

def find_user_by_email(email: str) -> Optional[UserInDB]:
    """Find user by email address (case-insensitive)."""
    users = load_users()
    email_lower = email.lower()
    for user in users:
        if user.email.lower() == email_lower:
            return user
    return None

def find_user_by_id(user_id: str) -> Optional[UserInDB]:
    """Find user by user ID."""
    users = load_users()
    for user in users:
        if user.id == user_id:
            return user
    return None

def add_user(user: UserInDB) -> bool:
    """Append new user to storage."""
    users = load_users()
    users.append(user)
    return save_users(users)
