from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    access_token: str
    refresh_token: str


class UserSetEmailRequest(BaseModel):
    email: EmailStr


class UserSetEmailResponse(BaseModel):
    email: EmailStr
    created_at: datetime
    updated_at: datetime


class UserSetPasswordRequest(BaseModel):
    password: str
    password_repeat: str


class UserSetPasswordResponse(BaseModel):
    email: EmailStr
    access_token: str
    refresh_token: str
