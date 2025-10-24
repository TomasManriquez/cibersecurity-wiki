"""
Modelo de Documento - Versión Simplificada
"""

from datetime import datetime
from typing import List
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Index, Enum, ARRAY
from sqlalchemy.orm import relationship
from app.core.database import Base


class DocumentCategory(str, Enum):
    """Categorías de documentos de ciberseguridad"""
    POLICIES = "policies"
    PROCEDURES = "procedures"
    INCIDENTS = "incidents"
    VULNERABILITIES = "vulnerabilities"
    TRAINING = "training"
    AUDIT = "audit"
    COMPLIANCE = "compliance"
    RISK_ASSESSMENT = "risk_assessment"
    SECURITY_ARCHITECTURE = "security_architecture"
    INCIDENT_RESPONSE = "incident_response"
    OTHER = "other"


class ConfidentialityLevel(str, Enum):
    """Niveles de confidencialidad"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


class DocumentStatus(str, Enum):
    """Estados del documento"""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Document(Base):
    """Modelo de documento para la wiki de ciberseguridad"""
    
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    slug = Column(String(250), unique=True, index=True, nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    
    # Categorización
    category = Column(String(50), default=DocumentCategory.OTHER, nullable=False)
    tags = Column(ARRAY(String), default=list, nullable=False)
    
    # Seguridad y acceso
    confidentiality_level = Column(
        String(20), 
        default=ConfidentialityLevel.INTERNAL, 
        nullable=False
    )
    status = Column(String(20), default=DocumentStatus.DRAFT, nullable=False)
    
    # Autor y metadata
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Versionado y estado
    version = Column(Integer, default=1, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    
    # Búsqueda y embeddings
    has_embeddings = Column(Boolean, default=False, nullable=False)
    last_embedding_update = Column(DateTime, nullable=True)
    
    # Relationships - Versión simplificada
    author = relationship("User", back_populates="documents")
    attachments = relationship("DocumentAttachment", back_populates="document", cascade="all, delete-orphan")
    embeddings = relationship("DocumentEmbedding", back_populates="document", cascade="all, delete-orphan")
    
    # Índices para búsqueda
    __table_args__ = (
        Index('idx_document_search', 'title', 'content'),
        Index('idx_document_category', 'category'),
        Index('idx_document_status', 'status'),
        Index('idx_document_confidentiality', 'confidentiality_level'),
        Index('idx_document_author', 'author_id'),
    )
    
    def __repr__(self):
        return f"<Document(id={self.id}, title='{self.title}', category='{self.category}')>"
    
    @property
    def is_published(self) -> bool:
        """Verificar si el documento está publicado"""
        return self.status == DocumentStatus.PUBLISHED
    
    @property
    def is_public(self) -> bool:
        """Verificar si el documento es público"""
        return self.confidentiality_level == ConfidentialityLevel.PUBLIC
    
    @property
    def tag_list(self) -> list:
        """Obtener lista de tags"""
        return self.tags or []
    
    def add_tag(self, tag: str):
        """Agregar tag al documento"""
        if self.tags is None:
            self.tags = []
        if tag not in self.tags:
            self.tags.append(tag)
    
    def remove_tag(self, tag: str):
        """Remover tag del documento"""
        if self.tags and tag in self.tags:
            self.tags.remove(tag)


class DocumentAttachment(Base):
    """Modelo para archivos adjuntos de documentos"""
    
    __tablename__ = "document_attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)
    
    # Metadata
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    document = relationship("Document", back_populates="attachments")
    uploaded_by = relationship("User")
    
    def __repr__(self):
        return f"<DocumentAttachment(id={self.id}, filename='{self.filename}')>"


class DocumentEmbedding(Base):
    """Modelo para embeddings de documentos (RAG)"""
    
    __tablename__ = "document_embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    chunk_id = Column(String(100), nullable=False, index=True)
    chunk_text = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    embedding_vector = Column(Text, nullable=False)  # JSON string
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    model_version = Column(String(50), nullable=False)
    
    # Relationships
    document = relationship("Document", back_populates="embeddings")
    
    def __repr__(self):
        return f"<DocumentEmbedding(id={self.id}, document_id={self.document_id}, chunk_id='{self.chunk_id}')>"
    
    __table_args__ = (
        Index('idx_embedding_document', 'document_id'),
        Index('idx_embedding_chunk', 'chunk_id'),
    )