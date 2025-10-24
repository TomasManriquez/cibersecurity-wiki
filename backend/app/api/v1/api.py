"""
API router principal - Versión Simplificada
"""

from fastapi import APIRouter

from app.api.v1 import auth, documents, chat

# Crear router principal
api_router = APIRouter()

# Incluir routers de diferentes módulos
api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(chat.router)