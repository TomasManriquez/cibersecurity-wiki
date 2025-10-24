"""
Servicio de autenticación y autorización - Versión Simplificada
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from fastapi import HTTPException, status
from app.core.security import (
    verify_password, 
    get_password_hash, 
    create_access_token, 
    create_refresh_token,
    verify_token
)
from app.core.logging import get_audit_logger, get_security_logger
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, LoginRequest
from app.core.config import settings

# Loggers
audit_logger = get_audit_logger()
security_logger = get_security_logger()


class AuthService:
    """Servicio de autenticación y gestión de usuarios"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Crear nuevo usuario"""
        # Verificar si el usuario ya existe
        existing_user = await self.db.execute(
            select(User).where(
                or_(
                    User.username == user_data.username,
                    User.email == user_data.email
                )
            )
        )
        
        if existing_user.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El usuario o email ya existe"
            )
        
        # Crear hash de contraseña
        hashed_password = get_password_hash(user_data.password)
        
        # Crear usuario
        user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            role=user_data.role,
            department=user_data.department,
            position=user_data.position,
            phone=user_data.phone,
            is_verified=True  # Por simplicidad en MVP
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        # Log de auditoría
        audit_logger.info(
            "Usuario creado",
            action="user_created",
            user_id=user.id,
            username=user.username,
            role=user.role
        )
        
        return user
    
    async def authenticate_user(self, login_data: LoginRequest, ip_address: str = None) -> Dict[str, Any]:
        """Autenticar usuario y generar tokens"""
        # Buscar usuario
        result = await self.db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        
        # Verificar credenciales
        if not user or not verify_password(login_data.password, user.hashed_password):
            # Log de intento fallido
            security_logger.warning(
                "Intento de login fallido",
                action="login_failed",
                username=login_data.username,
                ip_address=ip_address,
                reason="credenciales_invalidas"
            )
            
            # Incrementar intentos fallidos
            if user:
                user.failed_login_attempts += 1
                if user.failed_login_attempts >= settings.RATE_LIMIT_LOGIN_ATTEMPTS:
                    user.locked_until = datetime.utcnow() + timedelta(minutes=30)
                    security_logger.warning(
                        "Cuenta bloqueada por intentos fallidos",
                        user_id=user.id,
                        username=user.username,
                        ip_address=ip_address
                    )
                await self.db.commit()
            
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales inválidas"
            )
        
        # Verificar si la cuenta está activa
        if not user.is_active:
            security_logger.warning(
                "Intento de login en cuenta inactiva",
                user_id=user.id,
                username=user.username,
                ip_address=ip_address
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="La cuenta está desactivada"
            )
        
        # Verificar si la cuenta está bloqueada
        if user.is_locked:
            security_logger.warning(
                "Intento de login en cuenta bloqueada",
                user_id=user.id,
                username=user.username,
                ip_address=ip_address
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="La cuenta está bloqueada temporalmente"
            )
        
        # Resetear intentos fallidos
        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = datetime.utcnow()
        await self.db.commit()
        
        # Generar tokens
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "username": user.username,
                "role": user.role
            }
        )
        
        refresh_token = create_refresh_token(
            data={
                "sub": str(user.id),
                "username": user.username,
                "role": user.role
            }
        )
        
        # Log de login exitoso
        audit_logger.info(
            "Login exitoso",
            action="login",
            user_id=user.id,
            username=user.username,
            ip_address=ip_address
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user
        }
    
    async def refresh_token(self, refresh_token: str) -> Dict[str, str]:
        """Refrescar token de acceso"""
        try:
            payload = verify_token(refresh_token, "refresh")
            user_id = int(payload.get("sub"))
            
            # Verificar que el usuario existe y está activo
            result = await self.db.execute(
                select(User).where(
                    and_(
                        User.id == user_id,
                        User.is_active == True
                    )
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token inválido"
                )
            
            # Generar nuevo access token
            new_access_token = create_access_token(
                data={
                    "sub": str(user.id),
                    "username": user.username,
                    "role": user.role
                }
            )
            
            return {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }
            
        except Exception as e:
            security_logger.warning(
                "Error al refrescar token",
                error=str(e)
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Obtener usuario por ID"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Obtener usuario por username"""
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def update_user(self, user_id: int, update_data: Dict[str, Any]) -> Optional[User]:
        """Actualizar usuario"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        # Actualizar campos
        for field, value in update_data.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(user)
        
        # Log de auditoría
        audit_logger.info(
            "Usuario actualizado",
            action="user_updated",
            user_id=user.id,
            username=user.username,
            updated_fields=list(update_data.keys())
        )
        
        return user
    
    async def change_password(self, user_id: int, current_password: str, new_password: str) -> bool:
        """Cambiar contraseña de usuario"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(current_password, user.hashed_password):
            return False
        
        # Actualizar contraseña
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        await self.db.commit()
        
        # Log de auditoría
        audit_logger.info(
            "Contraseña cambiada",
            action="password_change",
            user_id=user.id,
            username=user.username
        )
        
        return True
    
    async def list_users(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> tuple:
        """Listar usuarios con paginación"""
        query = select(User).where(User.is_deleted == False)
        
        if role:
            query = query.where(User.role == role)
        
        if is_active is not None:
            query = query.where(User.is_active == is_active)
        
        # Contar total
        count_query = query.with_only_columns(func.count(User.id))
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Obtener usuarios
        query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
        result = await self.db.execute(query)
        users = result.scalars().all()
        
        return users, total
    
    async def deactivate_user(self, user_id: int) -> bool:
        """Desactivar usuario (soft delete)"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return False
        
        user.is_active = False
        user.updated_at = datetime.utcnow()
        await self.db.commit()
        
        # Log de auditoría
        audit_logger.info(
            "Usuario desactivado",
            action="user_deactivated",
            user_id=user.id,
            username=user.username
        )
        
        return True
    
    async def create_admin_user(self) -> User:
        """Crear usuario administrador inicial"""
        # Verificar si ya existe un admin
        result = await self.db.execute(
            select(User).where(User.role == UserRole.ADMIN)
        )
        
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un usuario administrador"
            )
        
        # Crear admin por defecto
        admin_data = UserCreate(
            username="admin",
            email="admin@cybersec.local",
            password="Admin@2025!",
            full_name="Administrador del Sistema",
            role=UserRole.ADMIN
        )
        
        return await self.create_user(admin_data)