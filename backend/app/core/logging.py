"""
Configuración de logging estructurado con structlog - Versión Simplificada
"""

import sys
import logging
import structlog
from app.core.config import settings


def setup_logging():
    """Configurar logging estructurado"""
    
    # Configurar logging estándar
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.AUDIT_LOG_LEVEL.upper()),
    )
    
    # Configurar structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_audit_logger():
    """Obtener logger para eventos de auditoría"""
    return structlog.get_logger("audit")


def get_security_logger():
    """Obtener logger para eventos de seguridad"""
    return structlog.get_logger("security")


def get_performance_logger():
    """Obtener logger para métricas de rendimiento"""
    return structlog.get_logger("performance")