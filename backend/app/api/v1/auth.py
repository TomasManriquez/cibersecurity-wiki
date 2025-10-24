"""
Endpoints de autenticación - Versión Simplificada
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserListResponse,
    LoginRequest, LoginResponse, RefreshTokenRequest,
    UserPasswordUpdate
)
from app.services.auth_service import AuthService
from app.core.logging import get_audit_logger

# Router
router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()
audit_logger = get_audit_logger()


@router.post("/register", response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN]))
):
    """Registrar nuevo usuario (solo admin)"""
    auth_service = AuthService(db)
    user = await auth_service.create_user(user_data)
    return user


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Iniciar sesión"""
    auth_service = AuthService(db)
    result = await auth_service.authenticate_user(
        login_data, 
        ip_address=request.client.host
    )
    return result


@router.post("/refresh")
async def refresh_token(
    token_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Refrescar token de acceso"""
    auth_service = AuthService(db)
    result = await auth_service.refresh_token(token_data.refresh_token)
    return result


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Cerrar sesión"""
    # En un sistema más complejo, aquí se invalidaría el token
    audit_logger.info(
        "Logout exitoso",
        action="logout",
        user_id=current_user.id,
        username=current_user.username
    )
    return {"message": "Logout exitoso"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Obtener información del usuario actual"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Actualizar perfil del usuario actual"""
    auth_service = AuthService(db)
    
    # Solo permitir actualizar ciertos campos
    update_dict = user_data.dict(exclude_unset=True)
    allowed_fields = ["full_name", "department", "position", "phone", "email"]
    filtered_dict = {k: v for k, v in update_dict.items() if k in allowed_fields}
    
    user = await auth_service.update_user(current_user.id, filtered_dict)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return user


@router.put("/me/password")
async def change_password(
    password_data: UserPasswordUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Cambiar contraseña del usuario actual"""
    auth_service = AuthService(db)
    success = await auth_service.change_password(
        current_user.id,
        password_data.current_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contraseña actual incorrecta"
        )
    
    return {"message": "Contraseña actualizada correctamente"}


# User Management Endpoints (Admin only)

@router.get("/users", response_model=UserListResponse)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    role: UserRole = None,
    is_active: bool = None,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """Listar usuarios (solo admin)"""
    auth_service = AuthService(db)
    users, total = await auth_service.list_users(skip, limit, role, is_active)
    
    return UserListResponse(
        users=users,
        total=total,
        page=skip // limit + 1,
        per_page=limit,
        pages=(total + limit - 1) // limit
    )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """Obtener usuario por ID (solo admin)"""
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return user


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """Actualizar usuario (solo admin)"""
    auth_service = AuthService(db)
    user = await auth_service.update_user(user_id, user_data.dict(exclude_unset=True))
    
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return user


@router.delete("/users/{user_id}")
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """Desactivar usuario (solo admin)"""
    auth_service = AuthService(db)
    success = await auth_service.deactivate_user(user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {"message": "Usuario desactivado correctamente"}


@router.post("/init-admin")
async def initialize_admin(
    db: AsyncSession = Depends(get_db)
):
    """Inicializar usuario administrador (solo una vez)"""
    auth_service = AuthService(db)
    
    try:
        user = await auth_service.create_admin_user()
        return {
            "message": "Usuario administrador creado correctamente",
            "username": user.username,
            "email": user.email
        }
    except HTTPException as e:
        raise e