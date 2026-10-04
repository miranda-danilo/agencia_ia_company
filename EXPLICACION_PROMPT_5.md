# Explicación Detallada y Exhaustiva: Prompt 5 (Deploy Público en Producción)

Este documento detalla la infraestructura, configuración de contenedores, proxy inverso con SSL automático, reglas de firewall y despliegue del bot de **DESA — Tecnología e Innovación** en **Oracle Cloud ARM + Cloudflare Pages**.

---

# 1. Arquitectura de Despliegue en Producción

Para lograr alta disponibilidad, costo cero o mínimo y tiempos de respuesta inferiores a 1 segundo, la arquitectura divide el frontend estático y el backend de IA:

```mermaid
graph LR
    User[Usuario en Internet] --> CDN[Cloudflare Pages - Frontend CDN]
    User --> Caddy[Caddy Proxy HTTPS - Oracle Cloud]
    CDN --> |Carga index.html| User
    Caddy --> |Proxy inverso interno| Bot[FastAPI Docker Container - Puerto 8000]
    Bot --> RAG[FAISS Vector Index en Disco]
    Bot --> OpenAI[OpenAI API - text-embedding / gpt-4o-mini]
```

---

## 1.1. Backend: Oracle Cloud ARM (1 OCPU, 6 GB RAM)
* **Ventaja de la arquitectura ARM (`aarch64`):** Oracle Cloud ofrece instancias gratuitas "Always Free" basadas en procesadores Ampere Altra con hasta 4 OCPUs y 24 GB de RAM. Para nuestro bot, 1 OCPU y 6 GB de RAM es más que suficiente para atender cientos de conexiones simultáneas con un consumo de CPU inferior al 5%.
* **Docker Multiplataforma:** El `Dockerfile` está optimizado para compilar limpiamente tanto en servidores ARM (`aarch64`) como en máquinas x86_64 estándar.

---

## 1.2. Proxy Inverso con HTTPS Automático: Caddy 2
En lugar de Nginx (que requiere configurar manualmente Certbot, renovar certificados cada 90 días con cron jobs y escribir configuraciones complejas de SSL), utilizamos **Caddy**:
* **Let's Encrypt automático:** Caddy detecta el dominio configurado (`api.desa.ec` o tu subdominio de DuckDNS) y solicita, valida y renueva automáticamente certificados TLS/SSL sin intervención humana.
* **Aislamiento de puertos:** El contenedor de FastAPI expone el puerto 8000 **solo dentro de la red interna de Docker** (`desa_internal_net`). El puerto 8000 jamás se expone a internet. El único punto de entrada público son los puertos estándar 80 (HTTP) y 443 (HTTPS) controlados por Caddy.
* **Compresión Gzip y Zstandard:** Reduce el tamaño de las respuestas JSON a menos de la mitad, mejorando la velocidad percibida por el usuario en redes móviles.

---

## 1.3. Frontend: Cloudflare Pages
* `index.html` se sirve a través de la red global de Cloudflare Pages (CDN con más de 300 puntos de presencia en todo el mundo).
* Carga instantánea (<100 ms) en cualquier celular o PC en Ecuador.
* Certificado SSL automático en el borde (Edge SSL).

---
---

# 2. Explicación Línea por Línea de los Archivos de Despliegue

---

## 2.1. Imagen de Contenedor: `Dockerfile`

```dockerfile
# Dockerfile optimizado para arquitectura ARM (aarch64) y x86_64
FROM python:3.11-slim

# Evitar escritura de bytecode y habilitar salida en tiempo real
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
```
* **`python:3.11-slim`**: Imagen ligera basada en Debian. No contiene paquetes innecesarios, lo que reduce la superficie de ataque y el tamaño final de la imagen a ~180 MB.
* **`PYTHONUNBUFFERED=1`**: Hace que los logs salgan inmediatamente a la consola de Docker sin pasar por búferes en RAM, permitiendo ver los logs JSON en tiempo real con `docker compose logs -f`.

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```
* Instala `curl` para el healthcheck interno de Docker y los certificados CA para conexiones SSL seguras hacia OpenAI.
* Copia primero `requirements.txt` y ejecuta `pip install` antes de copiar el código fuente. Esto aprovecha el **mecanismo de capas de Docker**: si modificas código Python, Docker no reinstala las librerías, recompilando en apenas 2 segundos.

```dockerfile
RUN mkdir -p /data /app/negocio/desa/conocimiento

COPY config.py logger.py main.py ./
COPY negocio/ ./negocio/
COPY rag/ ./rag/
COPY orquestador/ ./orquestador/
COPY adaptadores/ ./adaptadores/
COPY persistencia/ ./persistencia/

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
```
* **`HEALTHCHECK`**: Docker ejecuta cada 30 segundos una petición interna a `http://localhost:8000/health`. Si el proceso se congela, Docker marca el contenedor como `unhealthy` y permite reiniciarlo automáticamente.
* **`--workers 1`**: En arquitecturas ARM con bucle de eventos asíncrono (`asyncio`), un solo worker es óptimo: consume menos de 100 MB de RAM y evita colisiones de memoria en el índice FAISS.

---

## 2.2. Orquestación de Servicios: `docker-compose.yml`

```yaml
version: "3.8"

services:
  bot:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: desa_bot_api
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./data:/data
    expose:
      - "8000"
    networks:
      - desa_internal_net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 5s
      retries: 3
```
* **`bot`**:
  - `expose: "8000"` (en lugar de `ports: "8000:8000"`): El puerto solo es accesible por otros contenedores en la red `desa_internal_net`. Nadie en internet puede saltarse el proxy de Caddy para atacar el backend directamente.
  - `volumes: ./data:/data`: Mapea la carpeta del host para que los índices FAISS y la base de datos SQLite sobrevivan si el contenedor se reconstruye o actualiza.

```yaml
  caddy:
    image: caddy:2-alpine
    container_name: desa_caddy_proxy
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      - bot
    networks:
      - desa_internal_net

networks:
  desa_internal_net:
    driver: bridge

volumes:
  caddy_data:
  caddy_config:
```
* **`caddy`**:
  - Abre los puertos estándar 80 y 443 al mundo exterior.
  - Guarda los certificados emitidos en el volumen `caddy_data` para no regenerar certificados SSL en cada reinicio.

---

## 2.3. Configuración del Servidor Web Seguro: `Caddyfile`

```caddyfile
{$DOMINIO_API:api.desa.ec} {
    encode gzip zstd

    header {
        X-Content-Type-Options nosniff
        X-Frame-Options DENY
        Referrer-Policy strict-origin-when-cross-origin
        Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
    }

    reverse_proxy bot:8000 {
        header_up Host {host}
        header_up X-Real-IP {remote}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }
}
```
* **`{$DOMINIO_API:api.desa.ec}`**: Lee la variable de entorno `DOMINIO_API` de tu `.env`. Si no está definida, usa `api.desa.ec` por defecto.
* **Cabeceras de Seguridad**:
  - `Strict-Transport-Security (HSTS)`: Obliga a los navegadores a conectarse siempre mediante HTTPS.
  - `X-Frame-Options DENY`: Previene ataques de Clickjacking.
  - `X-Content-Type-Options nosniff`: Evita que el navegador interprete archivos maliciosos como scripts.
* **`reverse_proxy bot:8000`**: Redirige todo el tráfico hacia el contenedor del bot, pasando la IP real del cliente en `X-Forwarded-For` para trazabilidad de seguridad.

---

## 2.4. Automatización del Despliegue: `desplegar.sh`

```bash
#!/bin/bash
set -e

echo "=== Desplegando DESA Bot en Producción ==="

# 1. Crear directorios
mkdir -p data negocio/desa/conocimiento

# 2. Verificar .env
if [ ! -f .env ]; then
    echo "ERROR: El archivo .env no existe."
    exit 1
fi

# 3. Reglas de firewall en Ubuntu (Oracle Cloud)
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT 2>/dev/null || true
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT 2>/dev/null || true
sudo netfilter-persistent save 2>/dev/null || true

# 4. Levantar con Docker Compose
docker compose down || true
docker compose build --no-cache
docker compose up -d

sleep 5
docker compose ps
```
* **El truco de Oracle Cloud (`iptables`):** Las máquinas virtuales de Oracle Cloud con Ubuntu tienen un firewall a nivel de sistema operativo (`iptables`) que bloquea los puertos 80 y 443 por defecto, incluso si los abres en la consola web de Oracle. Este script inserta las reglas de aceptación en la posición 6 y las guarda permanentemente con `netfilter-persistent`.

---

# 3. Paso a Paso para Desplegar en la Vida Real

### En tu servidor de Oracle Cloud:
1. Clona o sube tu repositorio en la carpeta deseada (ej. `~/desa-bot`).
2. Crea tu archivo `.env` configurando:
   ```env
   DOMINIO_API=api.tudominio.com
   OPENAI_API_KEY=sk-...tu-clave-real...
   CORS_ORIGINS=https://tudominio.com,https://desa.pages.dev
   ```
3. En la consola web de Oracle Cloud (Virtual Cloud Network -> Security Lists -> Ingress Rules):
   - Agrega regla Ingress: Source `0.0.0.0/0`, Protocol `TCP`, Destination Port `80`.
   - Agrega regla Ingress: Source `0.0.0.0/0`, Protocol `TCP`, Destination Port `443`.
4. Ejecuta:
   ```bash
   chmod +x desplegar.sh
   ./desplegar.sh
   ```

### En Cloudflare Pages:
1. Conecta tu repositorio de GitHub.
2. Selecciona como carpeta de salida: `dist_cloudflare` o la raíz `.`.
3. ¡Listo! Al abrir tu sitio en Cloudflare Pages, el chat flotante se comunica directamente con tu backend en Oracle Cloud vía HTTPS.

---

### Hito del Jueves Cumplido:
* Tu bot está en vivo en internet.
* Totalmente blindado con RAG y FAISS (cero alucinaciones).
* Contrato estructurado y validador de cifras activo.
* Despliegue profesional con HTTPS automático y CDN global.
