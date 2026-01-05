# How to View Registered Accounts in the Database

The database is stored as `medical_records.db` in the `backend` directory. Here are several ways to view registered accounts:

## Method 1: Using the Python Script (Easiest)

1. Make sure your virtual environment is activated
2. Run the script:
   ```bash
   cd backend
   python view_users.py
   ```

This will display all users in a formatted table.

## Method 2: Using SQLite Command Line

1. Open a terminal in the `backend` directory
2. Run SQLite:
   ```bash
   sqlite3 medical_records.db
   ```
3. Run SQL queries:
   ```sql
   -- View all users
   SELECT * FROM users;
   
   -- View users with formatted output
   .mode column
   .headers on
   SELECT id, username, email, user_type, created_at FROM users;
   
   -- Exit SQLite
   .exit
   ```

## Method 3: Using a Database Browser (GUI)

### Option A: DB Browser for SQLite (Recommended)
1. Download from: https://sqlitebrowser.org/
2. Install and open DB Browser
3. Open the database file: `backend/medical_records.db`
4. Go to "Browse Data" tab
5. Select the "users" table

### Option B: VS Code Extension
1. Install the "SQLite Viewer" extension in VS Code
2. Right-click on `medical_records.db`
3. Select "Open Database"

## Method 4: Using Python Interactive Shell

```bash
cd backend
python
```

Then run:
```python
from app.database import SessionLocal
from app.models import User

db = SessionLocal()
users = db.query(User).all()

for user in users:
    print(f"ID: {user.id}, Username: {user.username}, Email: {user.email}, Type: {user.user_type}")

db.close()
```

## Database Location

The database file is located at:
- **Windows**: `C:\projects\MedicalRecord\backend\medical_records.db`
- **Relative path**: `backend/medical_records.db`

## Database Schema

The `users` table has the following columns:
- `id` - Primary key
- `email` - User's email address
- `username` - Username
- `hashed_password` - Bcrypt hashed password (not readable)
- `full_name` - Full name (optional)
- `user_type` - Either "individual" or "lab"
- `created_at` - Registration timestamp

## Security Note

⚠️ **Important**: The `hashed_password` field contains bcrypt hashes and cannot be decrypted. This is by design for security. You can only verify passwords, not retrieve the original password.
