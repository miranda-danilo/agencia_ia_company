#!/bin/bash
# Script de despliegue automático para DISAFY Bot en Oracle Cloud (ARM aarch64 / Ubuntu)
set -e

echo "=== Desplegando DISAFY Bot en Producción ==="

# 1. Detener contenedor antiguo de auratech-bot si está ocupando el puerto 8000
echo "Verificando contenedores previos en el puerto 8000..."
docker stop auratech-bot 2>/dev/null || true
docker rm auratech-bot 2>/dev/null || true

# 2. Crear directorios persistentes
mkdir -p data negocio/disafy/conocimiento

# 3. Si no existe .env en disafy-bot pero existe en auratech-bot, copiarlo
if [ ! -f .env ] && [ -f ../auratech-bot/.env ]; then
    echo "Importando .env desde ../auratech-bot/.env..."
    cp ../auratech-bot/.env .env
fi

if [ ! -f .env ]; then
    echo "ERROR: El archivo .env no existe. Copia .env.example a .env y configura tus claves."
    exit 1
fi

# 4. Asegurar que Caddy en el host tenga la ruta /health
if [ -f /etc/caddy/Caddyfile ] && ! grep -q "handle /health\*" /etc/caddy/Caddyfile; then
    echo "Actualizando /etc/caddy/Caddyfile para incluir /health..."
    sudo sed -i '/handle \/api\/\* {/i \    handle \/health\* {\n        reverse_proxy 127.0.0.1:8000\n    }' /etc/caddy/Caddyfile
    sudo systemctl reload caddy 2>/dev/null || true
fi

# 5. Construir y levantar contenedores con Docker Compose
echo "Construyendo y arrancando disafy_bot_api..."
docker compose down 2>/dev/null || true
docker compose build --no-cache
docker compose up -d

# 6. Esperar y verificar salud
sleep 6
docker compose ps
echo ""
echo "=== Estado del servicio ==="
curl -s http://127.0.0.1:8000/health || echo "Esperando a que Uvicorn termine de arrancar..."
echo ""
echo "=== Despliegue Completado con Éxito ==="
