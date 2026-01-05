"""
Debug script to check user login credentials
Run this from the backend directory: python debug_login.py
"""
import sys
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import SessionLocal
from app.models import User
from app.routes.auth import verify_password, get_password_hash

def debug_user(username: str, password: str):
    """Debug a user's login credentials"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        
        if not user:
            print(f"❌ User '{username}' not found in database")
            print("\nAvailable users:")
            all_users = db.query(User).all()
            for u in all_users:
                print(f"  - {u.username} ({u.email}) - Type: {u.user_type}")
            return
        
        print(f"\n✅ User found: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   Type: {user.user_type}")
        print(f"   Created: {user.created_at}")
        print(f"   Hashed password (first 50 chars): {user.hashed_password[:50]}...")
        
        # Test password verification
        print(f"\n🔐 Testing password verification...")
        is_valid = verify_password(password, user.hashed_password)
        
        if is_valid:
            print("✅ Password is CORRECT - login should work")
        else:
            print("❌ Password is INCORRECT")
            print("\nTroubleshooting:")
            print("1. Make sure you're using the correct password")
            print("2. Check if password was truncated during registration (>72 bytes)")
            print("3. Try resetting the password")
            
            # Show what the hash would be for the provided password
            print(f"\nTesting: If we hash your provided password, we get:")
            test_hash = get_password_hash(password)
            print(f"   New hash: {test_hash[:50]}...")
            print(f"   Matches stored hash: {test_hash == user.hashed_password}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python debug_login.py <username> <password>")
        print("\nExample: python debug_login.py labuser mypassword")
        sys.exit(1)
    
    username = sys.argv[1]
    password = sys.argv[2]
    
    debug_user(username, password)
