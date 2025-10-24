"""
Modelos para chat con IA - Versión Simplificada
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class MessageType(str, Enum):
    """Tipos de mensajes en el chat"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatSession(Base):
    """Modelo de sesión de chat"""
    
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Información de la sesión
    title = Column(String(200), nullable=True)  # Título autogenerado o personalizado
    session_uuid = Column(String(36), unique=True, nullable=False)
    
    # Estado de la sesión
    is_active = Column(Boolean, default=True, nullable=False)
    is_archived = Column(Boolean, default=False, nullable=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_message_at = Column(DateTime, nullable=True)
    
    # Relationships - Versión simplificada
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ChatSession(id={self.id}, user_id={self.user_id}, title='{self.title}')>"
    
    @property
    def message_count(self) -> int:
        """Número de mensajes en la sesión"""
        return len(self.messages)
    
    @property
    def is_expired(self) -> bool:
        """Verificar si la sesión ha expirado (30 días de inactividad)"""
        if not self.last_message_at:
            return False
        return datetime.utcnow() - self.last_message_at > datetime.timedelta(days=30)


class ChatMessage(Base):
    """Modelo de mensaje de chat"""
    
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    
    # Contenido del mensaje
    content = Column(Text, nullable=False)
    message_type = Column(String(20), nullable=False)
    
    # Metadata del mensaje
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    message_index = Column(Integer, nullable=False)  # Orden del mensaje en la conversación
    
    # Información de la IA
    model_used = Column(String(50), nullable=True)
    processing_time = Column(Integer, nullable=True)  # Tiempo en milisegundos
    token_count = Column(Integer, nullable=True)  # Número de tokens usados
    
    # Contexto y fuentes (para respuestas de IA)
    source_documents = Column(Text, nullable=True)  # JSON con documentos fuente
    citations = Column(Text, nullable=True)  # JSON con citaciones
    
    # Feedback del usuario
    user_feedback = Column(String(10), nullable=True)  # helpful, not_helpful
    feedback_reason = Column(Text, nullable=True)
    
    # Estado del mensaje
    is_edited = Column(Boolean, default=False, nullable=False)
    edited_at = Column(DateTime, nullable=True)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    
    def __repr__(self):
        return f"<ChatMessage(id={self.id}, session_id={self.session_id}, type='{self.message_type}', index={self.message_index})>"
    
    @property
    def is_from_user(self) -> bool:
        """Verificar si el mensaje es del usuario"""
        return self.message_type == MessageType.USER
    
    @property
    def is_from_assistant(self) -> bool:
        """Verificar si el mensaje es del asistente"""
        return self.message_type == MessageType.ASSISTANT
    
    @property
    def has_feedback(self) -> bool:
        """Verificar si el mensaje tiene feedback"""
        return self.user_feedback is not None