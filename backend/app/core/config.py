"""
Configuración de la aplicación usando Pydantic Settings - Versión Simplificada
"""

from typing import List, Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings
import secrets


class Settings(BaseSettings):
    """Configuración principal de la aplicación"""
    
    # App Configuration
    APP_NAME: str = Field(default="CyberSec Wiki MVP", env="APP_NAME")
    APP_VERSION: str = Field(default="1.0.0-simplified", env="APP_VERSION")
    APP_ENVIRONMENT: str = Field(default="development", env="APP_ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Database Configuration
    DATABASE_URL: str = Field(
        default="postgresql://postgres:password@localhost:5432/cybersec_wiki",
        env="DATABASE_URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=20, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=30, env="DATABASE_MAX_OVERFLOW")
    
    # Vector Database Configuration
    CHROMA_DB_PATH: str = Field(default="./chroma_db", env="CHROMA_DB_PATH")
    CHROMA_COLLECTION_NAME: str = Field(
        default="documents", env="CHROMA_COLLECTION_NAME"
    )
    
    # Security Configuration
    SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32),
        env="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=480, env="ACCESS_TOKEN_EXPIRE_MINUTES")  # 8 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=30, env="REFRESH_TOKEN_EXPIRE_DAYS")
    BCRYPT_ROUNDS: int = Field(default=12, env="BCRYPT_ROUNDS")
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        env="CORS_ORIGINS"
    )
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")
    CORS_ALLOW_METHODS: List[str] = Field(default=["*"], env="CORS_ALLOW_METHODS")
    CORS_ALLOW_HEADERS: List[str] = Field(default=["*"], env="CORS_ALLOW_HEADERS")
    
    # AI and Models Configuration
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    OLLAMA_MODEL: str = Field(default="llama3.2:3b", env="OLLAMA_MODEL")
    EMBEDDINGS_MODEL: str = Field(
        default="all-MiniLM-L6-v2", env="EMBEDDINGS_MODEL"
    )
    EMBEDDINGS_DEVICE: str = Field(default="cpu", env="EMBEDDINGS_DEVICE")
    
    # Redis and Celery Configuration
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(
        default="redis://localhost:6379/0", env="CELERY_RESULT_BACKEND"
    )
    
    # File Storage Configuration
    UPLOAD_DIR: str = Field(default="./uploads", env="UPLOAD_DIR")
    MAX_FILE_SIZE: int = Field(default=50000000, env="MAX_FILE_SIZE")  # 50MB
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=["pdf", "md", "txt", "json", "xml", "csv", "png", "jpg", "jpeg"],
        env="ALLOWED_EXTENSIONS"
    )
    
    # Security and Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    RATE_LIMIT_LOGIN_ATTEMPTS: int = Field(default=5, env="RATE_LIMIT_LOGIN_ATTEMPTS")
    RATE_LIMIT_LOGIN_WINDOW: int = Field(default=900, env="RATE_LIMIT_LOGIN_WINDOW")  # 15 minutes
    
    # Audit and Logging Configuration
    AUDIT_LOG_LEVEL: str = Field(default="INFO", env="AUDIT_LOG_LEVEL")
    LOG_RETENTION_DAYS: int = Field(default=90, env="LOG_RETENTION_DAYS")
    
    # Frontend Configuration
    REACT_APP_API_URL: str = Field(default="http://localhost:8000", env="REACT_APP_API_URL")
    REACT_APP_WS_URL: str = Field(default="ws://localhost:8000", env="REACT_APP_WS_URL")
    REACT_APP_OLLAMA_URL: str = Field(default="http://localhost:11434", env="REACT_APP_OLLAMA_URL")
    
    @validator("CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    @validator("ALLOWED_EXTENSIONS", pre=True)
    def assemble_allowed_extensions(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


# Instancia global de configuración
settings = Settings()