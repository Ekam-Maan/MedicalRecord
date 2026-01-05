"""
Simple script to view all registered users in the database
Run this from the backend directory: python view_users.py
"""
import sys
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import SessionLocal
from app.models import User

def view_users():
    """Display all users in the database"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        
        if not users:
            print("No users found in the database.")
            return
        
        print("\n" + "="*80)
        print(f"{'ID':<5} {'Username':<20} {'Email':<30} {'Type':<12} {'Created At'}")
        print("="*80)
        
        for user in users:
            print(f"{user.id:<5} {user.username:<20} {user.email:<30} {user.user_type.value:<12} {user.created_at}")
        
        print("="*80)
        print(f"\nTotal users: {len(users)}")
        
    except Exception as e:
        print(f"Error viewing users: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    view_users()
