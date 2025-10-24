"""
Schemas de chat para validación de datos - Versión Simplificada
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ChatQueryRequest(BaseModel):
    """Schema para solicitud de chat"""
    query: str
    session_id: Optional[int] = None
    stream: bool = False


class ChatQueryResponse(BaseModel):
    """Schema para respuesta de chat"""
    response: str
    session_id: int
    sources: List[dict]
    model_used: str
    processing_time: int


class ChatSessionResponse(BaseModel):
    """Schema para respuesta de sesión de chat"""
    id: int
    title: str
    created_at: str
    updated_at: str
    last_message_at: Optional[str]
    message_count: int


class ChatMessageResponse(BaseModel):
    """Schema para respuesta de mensaje de chat"""
    id: int
    session_id: int
    content: str
    message_type: str
    timestamp: str
    model_used: Optional[str]
    processing_time: Optional[int]
    user_feedback: Optional[str]


class FeedbackRequest(BaseModel):
    """Schema para solicitud de feedback"""
    feedback: str  # helpful, not_helpful
    reason: Optional[str] = None


class AIHealthStatus(BaseModel):
    """Schema para estado de la IA"""
    status: str
    model: str
    available: bool