from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    status
)

from sqlalchemy.orm import Session

from datetime import datetime

import uuid


from app.database import get_db

from app.schemas.user_schema import (
    UserSignup,
    UserSignin,
    UserUpdate,
    UserResponse
)

from app.models.user_model import User

from app.services.auth_service import (
    hash_password,
    verify_password
)

from app.utils.logger import logger


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# =====================================================
# POST - SIGNUP
# =====================================================

@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def signup(
    user: UserSignup,
    db: Session = Depends(get_db)
):

    try:

        # Check email
        existing_user = (
            db.query(User)
            .filter(User.email == user.email)
            .first()
        )

        if existing_user:

            logger.warning(
                f"Registration failed. "
                f"Email already exists: {user.email}"
            )

            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )


        # Create user
        new_user = User(

            id=str(uuid.uuid4()),

            name=user.name,

            email=user.email,

            age=user.age,

            password_hash=hash_password(
                user.password
            ),

            is_active=True,

            created_at=datetime.utcnow()
        )


        db.add(new_user)

        db.commit()

        db.refresh(new_user)


        logger.info(
            f"User registered successfully: {user.email}"
        )


        return new_user


    except HTTPException:

        raise


    except Exception as e:

        db.rollback()

        logger.exception(
            f"Signup error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =====================================================
# POST - SIGNIN
# =====================================================

@router.post("/signin")
def signin(
    user: UserSignin,
    db: Session = Depends(get_db)
):

    try:

        existing_user = (
            db.query(User)
            .filter(User.email == user.email)
            .first()
        )


        if not existing_user:

            logger.warning(
                f"Login failed. "
                f"Email not found: {user.email}"
            )

            raise HTTPException(
                status_code=404,
                detail="User not found"
            )


        # Check soft delete
        if not existing_user.is_active:

            logger.warning(
                f"Inactive user attempted login: "
                f"{user.email}"
            )

            raise HTTPException(
                status_code=403,
                detail="User account is inactive"
            )


        # Check password
        if not verify_password(
            user.password,
            existing_user.password_hash
        ):

            logger.warning(
                f"Wrong password: {user.email}"
            )

            raise HTTPException(
                status_code=401,
                detail="Invalid password"
            )


        logger.info(
            f"Login successful: {user.email}"
        )


        return {

            "message": "Login Success",

            "user": {

                "id": existing_user.id,

                "name": existing_user.name,

                "email": existing_user.email,

                "age": existing_user.age

            }
        }


    except HTTPException:

        raise


    except Exception as e:

        logger.exception(
            f"Signin error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =====================================================
# GET - ALL ACTIVE USERS
# =====================================================

@router.get(
    "/",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db)
):

    try:

        users = (
            db.query(User)
            .filter(User.is_active == True)
            .all()
        )

        logger.info(
            "Fetched all active users"
        )

        return users


    except Exception as e:

        logger.exception(
            f"Get users error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =====================================================
# GET - SINGLE USER
# =====================================================

@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: str,
    db: Session = Depends(get_db)
):

    try:

        user = (
            db.query(User)
            .filter(
                User.id == user_id,
                User.is_active == True
            )
            .first()
        )


        if not user:

            logger.warning(
                f"User not found: {user_id}"
            )

            raise HTTPException(
                status_code=404,
                detail="User not found"
            )


        logger.info(
            f"User fetched: {user_id}"
        )

        return user


    except HTTPException:

        raise


    except Exception as e:

        logger.exception(
            f"Get user error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =====================================================
# PUT - UPDATE USER
# =====================================================

@router.put(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):

    try:

        user = (
            db.query(User)
            .filter(
                User.id == user_id,
                User.is_active == True
            )
            .first()
        )


        if not user:

            logger.warning(
                f"Update failed. "
                f"User not found: {user_id}"
            )

            raise HTTPException(
                status_code=404,
                detail="User not found"
            )


        # Update only supplied fields

        if user_data.name is not None:

            user.name = user_data.name


        if user_data.age is not None:

            user.age = user_data.age


        user.updated_at = datetime.utcnow()


        db.commit()

        db.refresh(user)


        logger.info(
            f"User updated: {user_id}"
        )


        return user


    except HTTPException:

        raise


    except Exception as e:

        db.rollback()

        logger.exception(
            f"Update user error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =====================================================
# DELETE - SOFT DELETE
# =====================================================

@router.delete(
    "/{user_id}"
)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db)
):

    try:

        user = (
            db.query(User)
            .filter(User.id == user_id)
            .first()
        )


        if not user:

            logger.warning(
                f"Delete failed. "
                f"User not found: {user_id}"
            )

            raise HTTPException(
                status_code=404,
                detail="User not found"
            )


        if not user.is_active:

            raise HTTPException(
                status_code=400,
                detail="User already deleted"
            )


        # Soft delete

        user.is_active = False

        user.updated_at = datetime.utcnow()


        db.commit()


        logger.info(
            f"User soft deleted: {user_id}"
        )


        return {

            "message": "User deleted successfully",

            "user_id": user_id

        }


    except HTTPException:

        raise


    except Exception as e:

        db.rollback()

        logger.exception(
            f"Delete user error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )