from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserCreate(BaseModel):
    firstName: str = Field(..., min_length=2, description="User's first name")
    lastName: str = Field(..., min_length=1, description="User's last name")
    email: EmailStr
    phone: str = Field(..., min_length=10, description="10-digit mobile number")
    password: str = Field(..., min_length=6, description="User password")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    firstName: str
    lastName: str
    email: EmailStr
    phone: str

class UserInDB(BaseModel):
    id: str
    firstName: str
    lastName: str
    email: EmailStr
    phone: str
    password: str  # Hashed password

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
