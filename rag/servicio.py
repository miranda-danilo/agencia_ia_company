"""
Servicio unificado de RAG para DISAFY Bot.
Expone la función `consultar_conocimiento(pregunta)` requerida por la arquitectura.
Gestiona la indexación automática y recarga rápida en disco de FAISS.
"""

import os
from typing import Any, Dict, List

from config import settings
from logger import logger
from rag.chunker import cargar_documento, chunkear_markdown_semantico
from rag.embeddings import generador_embeddings
from rag.motor_faiss import MotorFAISS

_motor = MotorFAISS()
_inicializado = False


def inicializar_rag(forzar_reindexacion: bool = False):
    """Carga el índice desde disco o lo indexa a partir del markdown oficial."""
    global _inicializado, _motor
    
    ruta_bin = settings.RUTA_FAISS_INDEX
    ruta_meta = ruta_bin.replace(".bin", "_meta.json")
    ruta_md = os.path.join(settings.RUTA_CONOCIMIENTO, "informacion_oficial_disafy.md")

    if not forzar_reindexacion and _motor.cargar_de_disco(ruta_bin, ruta_meta):
        _inicializado = True
        return

    logger.info("Construyendo índice RAG desde informacion_oficial_disafy.md...")
    contenido_md = cargar_documento(ruta_md)
    fragmentos = chunkear_markdown_semantico(contenido_md, fuente="informacion_oficial_disafy.md")
    
    # Extraer textos para generar embeddings
    textos = [f"{item['titulo']}\n{item['texto']}" for item in fragmentos]
    vectores = generador_embeddings.generar_lote(textos)
    
    _motor.construir_indice(fragmentos, vectores)
    _motor.guardar_en_disco(ruta_bin, ruta_meta)
    _inicializado = True


def consultar_conocimiento(pregunta: str, top_k: int = 3) -> Dict[str, Any]:
    """
    Contrato canónico del RAG:
    {
        "estado": "ok" | "sin_resultados",
        "fragmentos": list[str],
        "puntaje_similitud": float,
        "fuentes": list[str]
    }
    """
    global _inicializado
    if not _inicializado:
        inicializar_rag()

    import re
    # Limpiar emojis o símbolos iniciales (como 🌐 o 🤖) para enfocar la búsqueda semántica
    pregunta_limpia = re.sub(r'[^\w\s\$\%\?]', ' ', pregunta).strip()
    if not pregunta_limpia:
        pregunta_limpia = pregunta

    # Generar vector para la pregunta
    vector_pregunta = generador_embeddings.generar(pregunta_limpia)
    
    # Buscar con el umbral configurado
    resultados, max_score = _motor.buscar(
        vector_query=vector_pregunta,
        top_k=top_k,
        umbral_similitud=settings.UMBRAL_SIMILITUD_RAG
    )

    if not resultados:
        return {
            "estado": "sin_resultados",
            "fragmentos": [],
            "puntaje_similitud": max_score,
            "fuentes": []
        }

    fragmentos_texto = [r["texto"] for r in resultados]
    fuentes_unicas = list(set(r.get("fuente", "informacion_oficial_disafy.md") for r in resultados))

    return {
        "estado": "ok",
        "fragmentos": fragmentos_texto,
        "puntaje_similitud": max_score,
        "fuentes": fuentes_unicas
    }
