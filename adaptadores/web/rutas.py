"""
Adaptador Web para DISAFY Bot.
Expone el endpoint POST /api/chat que conecta el widget de la página web
con el Orquestador y el RAG bajo el contrato estructurado.
"""

import uuid
import time
from threading import Lock
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from logger import logger
from orquestador.nucleo import procesar_mensaje

router = APIRouter(prefix="/api", tags=["Chat Web"])

_VENTANA_RATE_LIMIT_SEGUNDOS = 60
_MAX_SOLICITUDES_CHAT_POR_VENTANA = 20
_MAX_CLIENTES_RATE_LIMIT = 10_000
_solicitudes_chat: Dict[str, tuple[float, int]] = {}
_rate_limit_lock = Lock()


def _verificar_limite_chat(request: Request) -> None:
    ahora = time.monotonic()
    cliente = (
        request.headers.get("x-vercel-forwarded-for")
        or request.headers.get("x-real-ip")
        or (request.client.host if request.client else "unknown")
    ).split(",")[0].strip()

    with _rate_limit_lock:
        if cliente not in _solicitudes_chat and len(_solicitudes_chat) >= _MAX_CLIENTES_RATE_LIMIT:
            limite = ahora - _VENTANA_RATE_LIMIT_SEGUNDOS
            for ip, (inicio_cliente, _) in list(_solicitudes_chat.items()):
                if inicio_cliente < limite:
                    del _solicitudes_chat[ip]
            if len(_solicitudes_chat) >= _MAX_CLIENTES_RATE_LIMIT:
                raise HTTPException(
                    status_code=429,
                    detail="Demasiadas solicitudes. Inténtalo de nuevo en un minuto.",
                )

        inicio, cantidad = _solicitudes_chat.get(cliente, (ahora, 0))
        if ahora - inicio >= _VENTANA_RATE_LIMIT_SEGUNDOS:
            inicio, cantidad = ahora, 0
        if cantidad >= _MAX_SOLICITUDES_CHAT_POR_VENTANA:
            raise HTTPException(status_code=429, detail="Demasiadas solicitudes. Inténtalo de nuevo en un minuto.")

        _solicitudes_chat[cliente] = (inicio, cantidad + 1)
        if len(_solicitudes_chat) > _MAX_CLIENTES_RATE_LIMIT:
            limite = ahora - _VENTANA_RATE_LIMIT_SEGUNDOS
            for ip, (inicio_cliente, _) in list(_solicitudes_chat.items()):
                if inicio_cliente < limite:
                    del _solicitudes_chat[ip]


class PeticionChat(BaseModel):
    mensaje: str = Field(..., min_length=1, max_length=500, description="Mensaje del usuario")
    id_sesion: Optional[str] = Field(default=None, description="UUID de sesión del usuario")


class RespuestaChat(BaseModel):
    texto: str
    botones: List[Dict[str, Any]] = []
    enlaces: List[Dict[str, Any]] = []
    id_sesion: str


@router.post("/chat", response_model=RespuestaChat)
async def endpoint_chat_web(peticion: PeticionChat, request: Request) -> RespuestaChat:
    """
    Endpoint principal para el widget web flotante.
    Genera id_sesion seguro con UUID4 si no se proporciona uno válido.
    """
    _verificar_limite_chat(request)

    # 1. Asignar o validar UUID4 de sesión
    id_sesion = peticion.id_sesion
    if not id_sesion or len(id_sesion) < 8:
        id_sesion = f"web-{uuid.uuid4()}"
    else:
        # Sanitizar identificador de sesión para evitar inyecciones
        id_sesion = "".join(c for c in id_sesion if c.isalnum() or c in "-_")[:64]

    logger.info(
        f"Mensaje web recibido: '{peticion.mensaje}'",
        extra={"id_conversacion": id_sesion, "canal": "web"}
    )

    try:
        # 2. Llamada al orquestador (consulta RAG forzada, LLM determinista y validador de cifras)
        resultado = await procesar_mensaje(
            canal="web",
            id_usuario=id_sesion,
            texto=peticion.mensaje
        )

        return RespuestaChat(
            texto=resultado["texto"],
            botones=resultado.get("botones", []),
            enlaces=resultado.get("enlaces", []),
            id_sesion=id_sesion
        )
    except Exception as e:
        logger.error(f"Error interno procesando mensaje web: {e}", exc_info=True)
        # Mensaje de degradado elegante para el usuario
        return RespuestaChat(
            texto=(
                "En este momento presentamos una breve intermitencia técnica en el asistente. "
                "Para asesorarte de inmediato, puedes escribirnos directamente por WhatsApp "
                "a uno de nuestros agentes al +593 98 146 2870."
            ),
            botones=[],
            enlaces=[{
                "texto": "Abrir WhatsApp de Asesoría",
                "url": "https://wa.me/593981462870?text=Hola%2C%20quisiera%20asesor%C3%ADa%20para%20un%20proyecto."
            }],
            id_sesion=id_sesion
        )
