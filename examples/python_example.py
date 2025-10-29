"""
Example Python file for brAIn testing.
This file contains various Python concepts and patterns.
"""

import os
import json
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class User:
    """User data model."""
    name: str
    email: str
    age: int
    is_active: bool = True


class UserManager:
    """Manages user operations."""
    
    def __init__(self, db_path: str = "users.json"):
        self.db_path = db_path
        self.users: List[User] = []
        self.load_users()
    
    def load_users(self) -> None:
        """Load users from JSON file."""
        if os.path.exists(self.db_path):
            with open(self.db_path, 'r') as f:
                data = json.load(f)
                self.users = [User(**user) for user in data]
    
    def save_users(self) -> None:
        """Save users to JSON file."""
        data = [user.__dict__ for user in self.users]
        with open(self.db_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_user(self, name: str, email: str, age: int) -> User:
        """Add a new user."""
        user = User(name=name, email=email, age=age)
        self.users.append(user)
        self.save_users()
        return user
    
    def find_user_by_email(self, email: str) -> Optional[User]:
        """Find user by email address."""
        for user in self.users:
            if user.email == email:
                return user
        return None
    
    def get_active_users(self) -> List[User]:
        """Get all active users."""
        return [user for user in self.users if user.is_active]


def authenticate_user(email: str, password: str) -> bool:
    """
    Authenticate user with email and password.
    
    Args:
        email: User's email address
        password: User's password
        
    Returns:
        True if authentication successful, False otherwise
    """
    # TODO: Implement proper password hashing
    # TODO: Add rate limiting for failed attempts
    # TODO: Add logging for security events
    
    user_manager = UserManager()
    user = user_manager.find_user_by_email(email)
    
    if user and user.is_active:
        # This is a placeholder - implement proper password verification
        return True
    
    return False


def main():
    """Main function to demonstrate the user management system."""
    manager = UserManager()
    
    # Add some example users
    manager.add_user("Alice", "alice@example.com", 25)
    manager.add_user("Bob", "bob@example.com", 30)
    manager.add_user("Charlie", "charlie@example.com", 35)
    
    # Find a user
    user = manager.find_user_by_email("alice@example.com")
    if user:
        print(f"Found user: {user.name}")
    
    # Get active users
    active_users = manager.get_active_users()
    print(f"Active users: {len(active_users)}")


if __name__ == "__main__":
    main()
