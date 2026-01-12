from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import bcrypt
from ..database import get_db
from ..models import User
from ..schemas import UserCreate, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Security settings
SECRET_KEY = "your-secret-key-change-in-production"  # Change in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Configure bcrypt with truncation handling
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__ident="2b",  # Use bcrypt version 2b
    bcrypt__rounds=12
)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def truncate_password_for_bcrypt(password: str) -> str:
    """Truncate password to 72 bytes for bcrypt compatibility"""
    if not isinstance(password, str):
        password = str(password)
    
    # Encode to bytes to check length
    password_bytes = password.encode('utf-8')
    
    # If longer than 72 bytes, truncate safely
    if len(password_bytes) > 72:
        # Truncate to exactly 72 bytes
        truncated_bytes = password_bytes[:72]
        # Ensure we don't break UTF-8 sequences
        # Remove trailing bytes that are part of a multi-byte character
        while truncated_bytes and (truncated_bytes[-1] & 0xC0) == 0x80:
            truncated_bytes = truncated_bytes[:-1]
        password = truncated_bytes.decode('utf-8', errors='ignore')
    
    return password

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Truncate password for verification if needed
    plain_password = truncate_password_for_bcrypt(plain_password)
    
    # Convert to bytes and ensure it's exactly 72 bytes or less
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        # Remove incomplete UTF-8 sequences
        while password_bytes and (password_bytes[-1] & 0xC0) == 0x80:
            password_bytes = password_bytes[:-1]
    
    # Try bcrypt direct verification first
    try:
        # Ensure hashed_password is bytes
        if isinstance(hashed_password, str):
            hashed_bytes = hashed_password.encode('utf-8')
        else:
            hashed_bytes = hashed_password
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception as e:
        # Fallback to passlib if bcrypt direct check fails
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception:
            # If both fail, return False
            print(f"Password verification error: {e}")
            return False

def get_password_hash(password: str) -> str:
    # Truncate password before hashing to handle bcrypt's 72-byte limit
    password = truncate_password_for_bcrypt(password)
    
    # Convert to bytes and ensure it's exactly 72 bytes or less
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        # Remove incomplete UTF-8 sequences
        while password_bytes and (password_bytes[-1] & 0xC0) == 0x80:
            password_bytes = password_bytes[:-1]
    
    # Use bcrypt directly to ensure proper truncation
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # Return as string (passlib format)
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create new user - ensure password is truncated before hashing
    try:
        hashed_password = get_password_hash(user_data.password)
    except ValueError as e:
        if "password cannot be longer than 72 bytes" in str(e):
            # If still too long, force truncate
            truncated = truncate_password_for_bcrypt(user_data.password)
            hashed_password = get_password_hash(truncated)
        else:
            raise
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        user_type=user_data.user_type
    )
    print('adding...... '+ user_data.user_type + "  -  " + user_data.username )
    print(db_user)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    print("Yes!!!!!!!!!!!!!!!! + user name received: " + repr(form_data.username))
    user = db.query(User).filter(User.username == form_data.username).first()
    #print("Yes!!!!!!!!!!!!!!!! + user name fetched: " + repr(user.username))
    if not user or not verify_password(form_data.password, user.hashed_password):
        if(not user):
            print("not user " + user)
        else:
            print("wrong password")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "user": UserResponse.model_validate(user)}
