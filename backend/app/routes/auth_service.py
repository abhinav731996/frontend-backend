import uuid
from fastapi import APIRouter, HTTPException, status, Depends
from app.models.user import UserCreate, UserLogin, UserResponse, UserInDB, TokenResponse
from app.utils.password import hash_password, verify_password
from app.utils.jwt import create_access_token
from app.utils.user_store import find_user_by_email, add_user
from app.utils.auth_deps import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def signup(user_data: UserCreate):
    """Register a new user, hash their password, and save to json storage."""
    logger.info(f"Signup attempt for email: {user_data.email}")
    
    # Check if user already exists
    existing_user = find_user_by_email(user_data.email)
    if existing_user:
        logger.warning(f"Signup failed: Email {user_data.email} already exists")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered"
        )
    
    # Hash password and assign unique ID
    hashed_pwd = hash_password(user_data.password)
    user_id = uuid.uuid4().hex
    
    db_user = UserInDB(
        id=user_id,
        firstName=user_data.firstName,
        lastName=user_data.lastName,
        email=user_data.email,
        phone=user_data.phone,
        password=hashed_pwd
    )
    
    if not add_user(db_user):
        logger.error(f"Failed to persist user {user_data.email} to storage")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save user data"
        )
    
    logger.info(f"User {user_data.email} registered successfully with ID {user_id}")
    return UserResponse(
        id=db_user.id,
        firstName=db_user.firstName,
        lastName=db_user.lastName,
        email=db_user.email,
        phone=db_user.phone
    )

@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin):
    """Authenticate user with email & password and return a JWT access token."""
    logger.info(f"Login attempt for email: {credentials.email}")
    
    user = find_user_by_email(credentials.email)
    if not user or not verify_password(credentials.password, user.password):
        logger.warning(f"Login failed for email: {credentials.email} (invalid credentials)")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Generate JWT token
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email}
    )
    
    user_resp = UserResponse(
        id=user.id,
        firstName=user.firstName,
        lastName=user.lastName,
        email=user.email,
        phone=user.phone
    )
    
    logger.info(f"User {credentials.email} logged in successfully")
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_resp
    )

@router.get("/me", response_model=UserResponse)
def get_me(current_user: UserResponse = Depends(get_current_user)):
    """Fetch profile of currently authenticated user using JWT token."""
    logger.info(f"Fetched profile for user: {current_user.email}")
    return current_user
