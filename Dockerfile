# Dockerfile optimizado para arquitectura ARM (aarch64) y x86_64
FROM python:3.11-slim

# Evitar escritura de bytecode y habilitar salida en tiempo real
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Instalar dependencias del sistema mínimas para curl (healthcheck) y certificados
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Crear directorio de datos persistente (para SQLite y FAISS)
RUN mkdir -p /data /app/negocio/disafy/conocimiento

# Copiar el código fuente de la aplicación
COPY config.py logger.py main.py ./
COPY negocio/ ./negocio/
COPY rag/ ./rag/
COPY orquestador/ ./orquestador/
COPY adaptadores/ ./adaptadores/
COPY persistencia/ ./persistencia/

# Exponer el puerto interno de la API
EXPOSE 8000

# Healthcheck interno del contenedor
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Uvicorn ejecutado con 1 solo worker para optimización de recursos en ARM (1 OCPU)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
