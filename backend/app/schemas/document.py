"""
Schemas de documento para validación de datos - Versión Simplificada
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
from app.models.document import (
    DocumentCategory, 
    ConfidentialityLevel, 
    DocumentStatus
)


class Tag(BaseModel):
    """Schema para tag"""
    name: str = Field(..., min_length=1, max_length=50)
    
    @validator('name')
    def validate_tag(cls, v):
        # Remover espacios extras y convertir a minúsculas
        return v.strip().lower()


class DocumentBase(BaseModel):
    """Schema base para documento"""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    category: DocumentCategory = DocumentCategory.OTHER
    tags: List[str] = Field(default_factory=list)
    confidentiality_level: ConfidentialityLevel = ConfidentialityLevel.INTERNAL
    summary: Optional[str] = Field(None, max_length=1000)


class DocumentCreate(DocumentBase):
    """Schema para crear documento"""
    status: DocumentStatus = DocumentStatus.DRAFT
    
    @validator('tags')
    def validate_tags(cls, v):
        # Validar y limpiar tags
        cleaned_tags = []
        for tag in v:
            cleaned = tag.strip().lower()
            if cleaned and cleaned not in cleaned_tags:
                cleaned_tags.append(cleaned)
        return cleaned_tags[:10]  # Máximo 10 tags


class DocumentUpdate(BaseModel):
    """Schema para actualizar documento"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[DocumentCategory] = None
    tags: Optional[List[str]] = None
    confidentiality_level: Optional[ConfidentialityLevel] = None
    status: Optional[DocumentStatus] = None
    summary: Optional[str] = Field(None, max_length=1000)
    
    @validator('tags')
    def validate_tags(cls, v):
        if v is not None:
            cleaned_tags = []
            for tag in v:
                cleaned = tag.strip().lower()
                if cleaned and cleaned not in cleaned_tags:
                    cleaned_tags.append(cleaned)
            return cleaned_tags[:10]
        return v


class DocumentResponse(DocumentBase):
    """Schema de respuesta para documento"""
    id: int
    slug: str
    author_id: int
    author_username: str
    author_full_name: Optional[str]
    status: DocumentStatus
    version: int
    is_deleted: bool
    has_embeddings: bool
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime]
    last_embedding_update: Optional[datetime]
    
    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Schema para lista de documentos"""
    documents: List[DocumentResponse]
    total: int
    page: int
    per_page: int
    pages: int


class DocumentSearchResponse(BaseModel):
    """Schema para respuesta de búsqueda de documentos"""
    documents: List[DocumentResponse]
    total: int
    query: str
    took: float  # Tiempo de búsqueda en ms


class DocumentFilter(BaseModel):
    """Schema para filtros de documentos"""
    category: Optional[DocumentCategory] = None
    tags: Optional[List[str]] = None
    author_id: Optional[int] = None
    status: Optional[DocumentStatus] = None
    confidentiality_level: Optional[ConfidentialityLevel] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    has_embeddings: Optional[bool] = None


class DocumentAttachmentBase(BaseModel):
    """Schema base para archivo adjunto"""
    filename: str = Field(..., min_length=1, max_length=255)
    original_filename: str = Field(..., min_length=1, max_length=255)
    file_size: int = Field(..., ge=0)
    mime_type: str = Field(..., min_length=1, max_length=100)


class DocumentAttachmentCreate(DocumentAttachmentBase):
    """Schema para crear archivo adjunto"""
    document_id: int
    file_path: str = Field(..., min_length=1, max_length=500)


class DocumentAttachmentResponse(DocumentAttachmentBase):
    """Schema de respuesta para archivo adjunto"""
    id: int
    document_id: int
    uploaded_at: datetime
    uploaded_by_id: int
    uploaded_by_username: str
    
    class Config:
        from_attributes = True


class DocumentExportRequest(BaseModel):
    """Schema para solicitud de exportación"""
    format: str = Field(..., regex=r"^(pdf|markdown|json)$")
    include_attachments: bool = False


class DocumentStats(BaseModel):
    """Schema para estadísticas de documentos - Versión Simplificada"""
    total_documents: int
    published_documents: int
    draft_documents: int
    archived_documents: int
    documents_by_category: Dict[str, int]
    documents_by_confidentiality: Dict[str, int]
    recent_documents: List[DocumentResponse]


class DocumentEmbeddingStatus(BaseModel):
    """Schema para estado de embeddings de documento"""
    document_id: int
    has_embeddings: bool
    last_embedding_update: Optional[datetime]
    embedding_count: int
    model_version: Optional[str]