from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.jwt import decode_access_token
from app.utils.user_store import find_user_by_id
from app.models.user import UserResponse
from app.utils.logger import logger

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserResponse:
    """
    FastAPI dependency that extracts Bearer token, decodes JWT,
    validates user identity, and returns current user response object.
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        logger.warning("Unauthorized access attempt: Invalid or expired JWT token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token or token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        logger.warning("Unauthorized access attempt: Token missing 'sub' subject claim")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload invalid",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_db = find_user_by_id(user_id)
    if not user_db:
        logger.warning(f"Unauthorized access attempt: User {user_id} not found in database")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return UserResponse(
        id=user_db.id,
        firstName=user_db.firstName,
        lastName=user_db.lastName,
        email=user_db.email,
        phone=user_db.phone
    )
