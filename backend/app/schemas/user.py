from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    password: str = Field(..., min_length=6)
    id_card: str = Field(..., min_length=18, max_length=18)
    real_name: str = Field(..., min_length=2, max_length=50)


class UserLogin(BaseModel):
    username: str      # 支持用户名/手机/邮箱
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    phone: str
    real_name: str
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True
