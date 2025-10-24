"""
Endpoints de chat con IA - Versión Simplificada
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, func
from typing import List, Optional
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.services.ai_service import AIService
from app.core.logging import get_audit_logger

# Router
router = APIRouter(prefix="/chat", tags=["AI Chat"])
audit_logger = get_audit_logger()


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


@router.post("/query", response_model=ChatQueryResponse)
async def process_query(
    request: ChatQueryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Procesar consulta de chat con IA"""
    if len(request.query.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La consulta debe tener al menos 3 caracteres"
        )
    
    ai_service = AIService(db)
    
    try:
        result = await ai_service.process_query(
            query=request.query,
            user=current_user,
            session_id=request.session_id,
            stream=False
        )
        
        return ChatQueryResponse(
            response=result["response"],
            session_id=result["session_id"],
            sources=result["sources"],
            model_used=result["model_used"],
            processing_time=result["processing_time"]
        )
        
    except Exception as e:
        audit_logger.error(
            "Error procesando consulta de chat",
            error=str(e),
            user_id=current_user.id,
            query=request.query[:100]
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error procesando la consulta"
        )


@router.post("/query/stream")
async def process_query_stream(
    request: ChatQueryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Procesar consulta de chat con streaming"""
    if len(request.query.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La consulta debe tener al menos 3 caracteres"
        )
    
    ai_service = AIService(db)
    
    async def generate_stream():
        try:
            result = await ai_service.process_query(
                query=request.query,
                user=current_user,
                session_id=request.session_id,
                stream=True
            )
            
            # Enviar metadata inicial
            yield f"data: {json.dumps({
                'type': 'metadata',
                'session_id': result['session_id'],
                'model_used': result['model_used']
            })}\n\n"
            
            # Enviar respuesta en streaming
            yield f"data: {json.dumps({
                'type': 'response',
                'content': result['response']
            })}\n\n"
            
            # Enviar fuentes
            yield f"data: {json.dumps({
                'type': 'sources',
                'sources': result['sources']
            })}\n\n"
            
            # Enviar fin
            yield f"data: {json.dumps({
                'type': 'end',
                'processing_time': result['processing_time']
            })}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({
                'type': 'error',
                'error': str(e)
            })}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_chat_sessions(
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Listar sesiones de chat del usuario"""
    ai_service = AIService(db)
    sessions = await ai_service.list_chat_sessions(
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    return [
        ChatSessionResponse(
            id=session.id,
            title=session.title,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
            last_message_at=session.last_message_at.isoformat() if session.last_message_at else None,
            message_count=session.message_count
        )
        for session in sessions
    ]


@router.get("/sessions/{session_id}", response_model=List[ChatMessageResponse])
async def get_chat_history(
    session_id: int,
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Obtener historial de mensajes de una sesión"""
    ai_service = AIService(db)
    messages = await ai_service.get_chat_history(
        session_id=session_id,
        user_id=current_user.id,
        limit=limit
    )
    
    if not messages:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sesión no encontrada"
        )
    
    return [
        ChatMessageResponse(
            id=message.id,
            session_id=message.session_id,
            content=message.content,
            message_type=message.message_type,
            timestamp=message.timestamp.isoformat(),
            model_used=message.model_used,
            processing_time=message.processing_time,
            user_feedback=message.user_feedback
        )
        for message in messages
    ]


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    title: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Crear nueva sesión de chat"""
    ai_service = AIService(db)
    session = await ai_service.create_chat_session(
        user_id=current_user.id,
        title=title
    )
    
    return ChatSessionResponse(
        id=session.id,
        title=session.title,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
        last_message_at=session.last_message_at.isoformat() if session.last_message_at else None,
        message_count=0
    )


@router.post("/messages/{message_id}/feedback")
async def update_message_feedback(
    message_id: int,
    feedback_request: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Actualizar feedback de un mensaje"""
    ai_service = AIService(db)
    success = await ai_service.update_message_feedback(
        message_id=message_id,
        user_id=current_user.id,
        feedback=feedback_request.feedback,
        reason=feedback_request.reason
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mensaje no encontrado"
        )
    
    return {"message": "Feedback actualizado correctamente"}


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Eliminar sesión de chat"""
    ai_service = AIService(db)
    success = await ai_service.delete_chat_session(
        session_id=session_id,
        user_id=current_user.id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sesión no encontrada"
        )
    
    return {"message": "Sesión eliminada correctamente"}


@router.get("/health")
async def check_ai_health(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Verificar estado del servicio de IA"""
    ai_service = AIService(db)
    is_available = await ai_service.check_model_availability()
    
    return {
        "status": "healthy" if is_available else "unhealthy",
        "model": ai_service.model_name,
        "available": is_available
    }