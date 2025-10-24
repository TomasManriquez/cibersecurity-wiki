"""
Modelos de auditoría y logs - Versión Simplificada
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class AuditAction(str, Enum):
    """Tipos de acciones de auditoría"""
    # Authentication
    LOGIN = "login"
    LOGIN_FAILED = "login_failed"
    LOGOUT = "logout"
    PASSWORD_CHANGE = "password_change"
    ACCOUNT_LOCKED = "account_locked"
    
    # User Management
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    USER_ROLE_CHANGED = "user_role_changed"
    
    # Document Management
    DOCUMENT_CREATED = "document_created"
    DOCUMENT_UPDATED = "document_updated"
    DOCUMENT_DELETED = "document_deleted"
    DOCUMENT_VIEWED = "document_viewed"
    DOCUMENT_EXPORTED = "document_exported"
    
    # AI Interactions
    AI_QUERY = "ai_query"
    AI_RESPONSE = "ai_response"
    
    # Security
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    PERMISSION_DENIED = "permission_denied"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"


class AuditLog(Base):
    """Modelo de log de auditoría"""
    
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Usuario que realizó la acción
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    username = Column(String(50), nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(Text, nullable=True)
    
    # Información de la acción
    action = Column(String(50), nullable=False, index=True)
    resource_type = Column(String(50), nullable=True)  # Tipo de recurso afectado
    resource_id = Column(String(100), nullable=True)   # ID del recurso afectado
    
    # Detalles de la acción
    description = Column(Text, nullable=True)
    details = Column(JSON, nullable=True)  # Datos adicionales en formato JSON
    
    # Resultado de la acción
    success = Column(String(10), default="success", nullable=False)  # success, failure
    error_message = Column(Text, nullable=True)
    
    # Metadata
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    session_id = Column(String(100), nullable=True)
    request_id = Column(String(100), nullable=True)
    
    # Relationships - Versión simplificada
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', user='{self.username}', timestamp='{self.timestamp}')>"