"""
Schemas de usuario para validación de datos - Versión Simplificada
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator
from app.models.user import UserRole


class UserBase(BaseModel):
    """Schema base para usuario"""
    username: str = Field(..., min_length=3, max_length=50, regex=r"^[a-zA-Z0-9_-]+$")
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)
    role: UserRole = UserRole.USER_READER
    department: Optional[str] = Field(None, max_length=100)
    position: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)


class UserCreate(UserBase):
    """Schema para crear usuario"""
    password: str = Field(..., min_length=12, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('La contraseña debe contener al menos una mayúscula')
        if not any(c.islower() for c in v):
            raise ValueError('La contraseña debe contener al menos una minúscula')
        if not any(c.isdigit() for c in v):
            raise ValueError('La contraseña debe contener al menos un número')
        if not any(c in '!@#$%^&*(),.?":{}|<>' for c in v):
            raise ValueError('La contraseña debe contener al menos un símbolo especial')
        return v


class UserUpdate(BaseModel):
    """Schema para actualizar usuario"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)
    role: Optional[UserRole] = None
    department: Optional[str] = Field(None, max_length=100)
    position: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    is_active: Optional[bool] = None


class UserPasswordUpdate(BaseModel):
    """Schema para cambiar contraseña"""
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=12, max_length=100)
    
    @validator('new_password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('La contraseña debe contener al menos una mayúscula')
        if not any(c.islower() for c in v):
            raise ValueError('La contraseña debe contener al menos una minúscula')
        if not any(c.isdigit() for c in v):
            raise ValueError('La contraseña debe contener al menos un número')
        if not any(c in '!@#$%^&*(),.?":{}|<>' for c in v):
            raise ValueError('La contraseña debe contener al menos un símbolo especial')
        return v


class UserResponse(UserBase):
    """Schema de respuesta para usuario"""
    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Schema para lista de usuarios"""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int
    pages: int


class UserProfileResponse(UserResponse):
    """Schema de perfil de usuario extendido"""
    document_count: int = 0
    failed_login_attempts: int = 0
    is_locked: bool = False


class LoginRequest(BaseModel):
    """Schema para request de login"""
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    """Schema para respuesta de login"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class RefreshTokenRequest(BaseModel):
    """Schema para refrescar token"""
    refresh_token: str = Field(..., min_length=1)


class TokenPayload(BaseModel):
    """Schema para payload del token JWT"""
    sub: str
    exp: datetime
    type: str
    username: Optional[str] = None
    role: Optional[str] = None