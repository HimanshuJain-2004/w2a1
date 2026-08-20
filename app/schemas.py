from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any

class AuthInput(BaseModel):
    email: str = Field(default="", description="User email address")
    password: str = Field(default="", description="User password")

class UserInfo(BaseModel):
    id: str
    email: str
    created_at: Optional[str] = None

class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: UserInfo

class ProfileResponse(BaseModel):
    id: str
    email: str
    created_at: Optional[str] = None
    role: str = "authenticated_user"

class MessageResponse(BaseModel):
    message: str
