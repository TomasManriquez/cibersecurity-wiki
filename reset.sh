#!/bin/bash
echo "🧹 Limpiando proyecto Docker..."

# Detener todos los contenedores
docker-compose -f docker-compose-simplified.yml down -v

# Eliminar contenedores huérfanos
docker container prune -f

# Eliminar volúmenes
docker volume rm simplified_postgres_data 2>/dev/null || true
docker volume rm simplified_redis_data 2>/dev/null || true
docker volume rm simplified_ollama_data 2>/dev/null || true
docker volume rm simplified_uploads_data 2>/dev/null || true

# Eliminar imágenes del proyecto
docker images | grep "simplified" | awk '{print $3}' | xargs docker rmi -f 2>/dev/null || true

# Crear directorios con permisos
mkdir -p postgres_data
chmod 777 postgres_data

echo "✅ Limpieza completa"
echo "📦 Reconstruyendo..."

# Reconstruir
docker-compose -f docker-compose-simplified.yml build --no-cache

echo "🚀 Iniciando servicios..."
docker-compose -f docker-compose-simplified.yml up -d

echo "📊 Verificando estado..."
sleep 10
docker-compose -f docker-compose-simplified.yml ps

echo "📜 Ver logs con:"
echo "docker-compose -f docker-compose-simplified.yml logs -f"

