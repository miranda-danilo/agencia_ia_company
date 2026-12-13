"""
Punto de entrada principal FastAPI para DISAFY AI Bot.
"""

import sys
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict, Any

# Configurar salida UTF-8 en consola para Windows
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import os
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from adaptadores.web.rutas import router as web_router
from config import settings
from logger import logger
from negocio.disafy.datos_negocio import DATOS_NEGOCIO


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(
        f"Iniciando {settings.APP_NAME} en entorno [{settings.APP_ENV}]. "
        f"Negocio activo: {DATOS_NEGOCIO['nombre_comercial']}"
    )
    yield
    logger.info(f"Deteniendo {settings.APP_NAME} limpiamente.")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_DEBUG else None,
    redoc_url=None,
)

# Soporte para Private Network Access (PNA) cuando se prueba desde file:// o redes privadas
class PNAMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        if request.headers.get("access-control-request-private-network") == "true":
            response.headers["Access-Control-Allow-Private-Network"] = "true"
        return response

app.add_middleware(PNAMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

# Montar routers de adaptadores
app.include_router(web_router)

# Servir frontend estático en desarrollo local
if os.path.isdir("assets"):
    app.mount("/assets", StaticFiles(directory="assets"), name="assets")

@app.get("/", response_class=FileResponse)
async def serve_index():
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return JSONResponse({"status": "ok", "app": settings.APP_NAME})

@app.get("/health", response_class=JSONResponse)
async def health_check() -> Dict[str, Any]:
    logger.info("Health check consultado exitosamente.")
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "negocio": DATOS_NEGOCIO["nombre_comercial"],
        "zona_horaria": DATOS_NEGOCIO["zona_horaria"],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.APP_DEBUG,
    )
