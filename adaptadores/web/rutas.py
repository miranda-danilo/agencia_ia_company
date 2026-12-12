"""
Adaptador Web para DISAFY Bot.
Expone el endpoint POST /api/chat que conecta el widget de la página web
con el Orquestador y el RAG bajo el contrato estructurado.
"""

import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from logger import logger
from orquestador.nucleo import procesar_mensaje

router = APIRouter(prefix="/api", tags=["Chat Web"])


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
                "a Danilo (+593 98 146 2870) o Jeremy (+593 97 889 5693)."
            ),
            botones=[],
            enlaces=[{
                "texto": "Abrir WhatsApp de Asesoría",
                "url": "https://wa.me/593981462870?text=Hola%2C%20quisiera%20asesor%C3%ADa%20para%20un%20proyecto."
            }],
            id_sesion=id_sesion
        )
