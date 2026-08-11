from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserSignup(BaseModel):

    name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    email: EmailStr

    age: int = Field(
        ...,
        ge=18
    )

    password: str = Field(
        ...,
        min_length=6
    )


class UserSignin(BaseModel):

    email: EmailStr

    password: str


class UserUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    age: int | None = Field(
        default=None,
        ge=18
    )


class UserResponse(BaseModel):

    id: str

    name: str

    email: EmailStr

    age: int

    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )