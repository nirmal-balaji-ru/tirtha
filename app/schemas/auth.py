from typing import Optional
from pydantic import BaseModel, Field


class AuthSignUpRequest(BaseModel):
    email: str = Field(..., min_length=3, description="User email address")
    password: str = Field(..., min_length=6, description="Account password (min 6 chars)")
    full_name: str = Field(default="TIRTHA User", description="Display name")
    role: str = Field(default="artisan", description="artisan | hearassist_artisan | buyer")
    craft_category: Optional[str] = Field(default=None, description="Primary craft category")


class AuthLoginRequest(BaseModel):
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=1)


class AuthMagicLinkRequest(BaseModel):
    email: str = Field(..., min_length=3)
    redirect_to: Optional[str] = None


class AuthUserProfile(BaseModel):
    id: str
    email: str
    full_name: str
    role: str = "artisan"
    is_deaf_artisan: bool = False
    craft_category: Optional[str] = None
    mode: str = "supabase"


class AuthResponse(BaseModel):
    success: bool
    message: str
    mode: str = "supabase"
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    user: Optional[AuthUserProfile] = None
    requires_email_confirmation: bool = False
