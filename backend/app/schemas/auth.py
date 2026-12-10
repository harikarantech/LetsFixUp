from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    role: Optional[str] = Field(default="citizen", description="Default role is citizen")


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class MembershipOut(BaseModel):
    id: str
    organization_id: str
    role: str
    membership_status: str

    model_config = {"from_attributes": True}


class UserOut(BaseModel):
    id: str
    full_name: str
    email: str
    account_status: str
    created_at: datetime
    memberships: List[MembershipOut] = []

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut
