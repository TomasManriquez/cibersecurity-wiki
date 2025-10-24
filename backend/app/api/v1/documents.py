"""
Endpoints de gestión de documentos - Versión Simplificada
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, desc
from typing import List, Optional
import os
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.document import (
    Document, DocumentCategory, ConfidentialityLevel, DocumentStatus
)
from app.schemas.document import (
    DocumentCreate, DocumentUpdate, DocumentResponse, DocumentListResponse,
    DocumentFilter, DocumentSearchResponse, DocumentAttachmentResponse,
    DocumentExportRequest, DocumentStats
)
from app.services.document_service import DocumentService
from app.services.export_service import ExportService
from app.core.config import settings
from app.core.logging import get_audit_logger

# Router
router = APIRouter(prefix="/documents", tags=["Documents"])
audit_logger = get_audit_logger()


@router.post("/", response_model=DocumentResponse)
async def create_document(
    document_data: DocumentCreate,
    files: Optional[List[UploadFile]] = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Crear nuevo documento"""
    # Verificar permisos
    if not (current_user.is_admin or current_user.is_seremi_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para crear documentos"
        )
    
    document_service = DocumentService(db)
    document = await document_service.create_document(
        document_data=document_data,
        author_id=current_user.id,
        files=files
    )
    
    return document


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[DocumentCategory] = None,
    status: Optional[DocumentStatus] = None,
    confidentiality_level: Optional[ConfidentialityLevel] = None,
    author_id: Optional[int] = None,
    search: Optional[str] = None,
    has_embeddings: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Listar documentos con filtros"""
    document_service = DocumentService(db)
    
    # Crear filtros
    filters = DocumentFilter(
        category=category,
        status=status,
        confidentiality_level=confidentiality_level,
        author_id=author_id,
        has_embeddings=has_embeddings
    )
    
    documents, total = await document_service.list_documents(
        user=current_user,
        skip=skip,
        limit=limit,
        filters=filters,
        search_query=search
    )
    
    return DocumentListResponse(
        documents=documents,
        total=total,
        page=skip // limit + 1,
        per_page=limit,
        pages=(total + limit - 1) // limit
    )


@router.get("/search", response_model=DocumentSearchResponse)
async def search_documents(
    q: str = Query(..., min_length=3),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Buscar documentos por texto"""
    document_service = DocumentService(db)
    
    start_time = datetime.utcnow()
    documents = await document_service.search_documents(
        query=q,
        user=current_user,
        limit=limit
    )
    end_time = datetime.utcnow()
    
    return DocumentSearchResponse(
        documents=documents,
        total=len(documents),
        query=q,
        took=(end_time - start_time).total_seconds() * 1000
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Obtener documento por ID"""
    document_service = DocumentService(db)
    document = await document_service.get_document(document_id, current_user)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )
    
    return document


@router.get("/slug/{slug}", response_model=DocumentResponse)
async def get_document_by_slug(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Obtener documento por slug"""
    document_service = DocumentService(db)
    document = await document_service.get_document_by_slug(slug, current_user)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )
    
    return document


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Actualizar documento"""
    document_service = DocumentService(db)
    document = await document_service.update_document(
        document_id=document_id,
        update_data=document_data,
        user=current_user
    )
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado o sin permisos"
        )
    
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Eliminar documento"""
    document_service = DocumentService(db)
    success = await document_service.delete_document(document_id, current_user)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado o sin permisos"
        )
    
    return {"message": "Documento eliminado correctamente"}


@router.post("/{document_id}/attachments", response_model=DocumentAttachmentResponse)
async def upload_attachment(
    document_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Subir archivo adjunto a documento"""
    # Verificar permisos
    if not (current_user.is_admin or current_user.is_seremi_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para subir archivos"
        )
    
    # Verificar tipo de archivo
    if file.content_type not in [
        "application/pdf",
        "image/png", "image/jpeg", "image/jpg",
        "text/markdown", "text/plain"
    ]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de archivo no permitido"
        )
    
    # Verificar tamaño
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Archivo demasiado grande"
        )
    
    document_service = DocumentService(db)
    attachment = await document_service._create_attachment(
        document_id=document_id,
        file=file,
        uploaded_by_id=current_user.id
    )
    
    return attachment


@router.get("/{document_id}/attachments", response_model=List[DocumentAttachmentResponse])
async def list_attachments(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Listar archivos adjuntos de un documento"""
    from sqlalchemy.orm import joinedload
    
    result = await db.execute(
        select(Document).where(
            Document.id == document_id
        ).options(joinedload(Document.attachments))
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )
    
    return list(document.attachments)


@router.get("/{document_id}/export")
async def export_document(
    document_id: int,
    format: str = "pdf",
    include_attachments: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Exportar documento en formato especificado"""
    document_service = DocumentService(db)
    document = await document_service.get_document(document_id, current_user)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )
    
    export_service = ExportService()
    
    if format == "pdf":
        file_path = await export_service.export_to_pdf(document, include_attachments)
        media_type = "application/pdf"
        filename = f"{document.slug}.pdf"
    elif format == "markdown":
        file_path = await export_service.export_to_markdown(document, include_attachments)
        media_type = "text/markdown"
        filename = f"{document.slug}.md"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de exportación no soportado"
        )
    
    # Log de auditoría
    audit_logger.info(
        "Documento exportado",
        action="document_exported",
        document_id=document.id,
        title=document.title,
        format=format,
        user_id=current_user.id,
        username=current_user.username
    )
    
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename,
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get("/stats/overview", response_model=DocumentStats)
async def get_document_stats(
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """Obtener estadísticas de documentos (solo admin) - Versión Simplificada"""
    from sqlalchemy import func, desc
    
    # Contar documentos por estado
    result = await db.execute(
        select(Document.status, func.count(Document.id))
        .where(Document.is_deleted == False)
        .group_by(Document.status)
    )
    status_counts = dict(result.fetchall())
    
    # Contar documentos por categoría
    result = await db.execute(
        select(Document.category, func.count(Document.id))
        .where(Document.is_deleted == False)
        .group_by(Document.category)
    )
    category_counts = dict(result.fetchall())
    
    # Contar documentos por nivel de confidencialidad
    result = await db.execute(
        select(Document.confidentiality_level, func.count(Document.id))
        .where(Document.is_deleted == False)
        .group_by(Document.confidentiality_level)
    )
    confidentiality_counts = dict(result.fetchall())
    
    # Documentos recientes
    result = await db.execute(
        select(Document)
        .where(Document.is_deleted == False)
        .order_by(desc(Document.created_at))
        .limit(10)
    )
    recent_documents = list(result.scalars().all())
    
    return DocumentStats(
        total_documents=sum(status_counts.values()),
        published_documents=status_counts.get(DocumentStatus.PUBLISHED, 0),
        draft_documents=status_counts.get(DocumentStatus.DRAFT, 0),
        archived_documents=status_counts.get(DocumentStatus.ARCHIVED, 0),
        documents_by_category=category_counts,
        documents_by_confidentiality=confidentiality_counts,
        recent_documents=recent_documents
    )


@router.get("/categories", response_model=List[str])
async def get_categories(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Obtener lista de categorías disponibles"""
    return [category.value for category in DocumentCategory]


@router.get("/confidentiality-levels", response_model=List[str])
async def get_confidentiality_levels(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Obtener lista de niveles de confidencialidad"""
    return [level.value for level in ConfidentialityLevel]