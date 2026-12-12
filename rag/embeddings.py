"""
Módulo de Embeddings para DISAFY Bot.
Genera vectores normalizados L2 (dimensión 1536) utilizando text-embedding-3-small de OpenAI.
Incluye un motor determinista local para disafyrrollo sin API key o pruebas offline.
"""

import hashlib
import re
import unicodedata
from typing import List
import numpy as np
from openai import OpenAI

from config import settings
from logger import logger

DIMENSION_EMBEDDINGS = 1536


def normalizar_vector_l2(v: np.ndarray) -> np.ndarray:
    """Normaliza un vector para que su norma L2 sea 1.0 (permite usar producto interno como similitud coseno)."""
    norma = np.linalg.norm(v)
    if norma == 0:
        return v
    return v / norma


def _limpiar_texto(texto: str) -> str:
    """Remueve tildes y pasa a minúsculas para robustez semántica en español."""
    texto_norm = unicodedata.normalize('NFD', texto)
    texto_sin_tildes = "".join(c for c in texto_norm if unicodedata.category(c) != 'Mn')
    return texto_sin_tildes.lower()


def _generar_embedding_local_deterministico(texto: str, dimension: int = DIMENSION_EMBEDDINGS) -> np.ndarray:
    """
    Generador de embeddings local determinista basado en hashing de n-gramas y bolsa de palabras.
    Garantiza que fragmentos semánticamente afines (palabras clave compartidas) tengan alta similitud coseno,
    permitiendo pruebas y disafyrrollo sin necesidad de conexión activa a OpenAI.
    """
    vec = np.zeros(dimension, dtype=np.float32)
    texto_limpio = _limpiar_texto(texto)
    palabras = re.findall(r'\b\w+\b', texto_limpio)
    
    for palabra in palabras:
        h = int(hashlib.sha256(palabra.encode('utf-8')).hexdigest(), 16)
        indice_1 = h % dimension
        indice_2 = (h >> 16) % dimension
        indice_3 = (h >> 32) % dimension
        vec[indice_1] += 1.0
        vec[indice_2] += 0.5
        vec[indice_3] += 0.25

    # Bigramas para capturar pares de palabras ("bot whatsapp", "landing page", "google calendar", "diagnostico gratuito")
    for i in range(len(palabras) - 1):
        bigrama = f"{palabras[i]}_{palabras[i+1]}"
        h_bi = int(hashlib.md5(bigrama.encode('utf-8')).hexdigest(), 16)
        vec[h_bi % dimension] += 2.0

    return normalizar_vector_l2(vec)


class GeneradorEmbeddings:
    """Clase unificada para generación de embeddings por API o fallback local."""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.modelo = settings.EMBEDDING_MODEL
        # Solo intentar llamar a OpenAI si es una key real que empiece con sk- y no sea mock
        self.usar_api = bool(
            self.api_key and 
            self.api_key.startswith("sk-") and
            not self.api_key.startswith("sk-tu-") and
            self.api_key not in ("mock-key-for-local-dev", "mock-dev-key")
        )
        self.client = OpenAI(api_key=self.api_key) if self.usar_api else None

    def generar(self, texto: str) -> np.ndarray:
        """Genera el embedding normalizado para un solo texto."""
        return self.generar_lote([texto])[0]

    def generar_lote(self, textos: List[str]) -> np.ndarray:
        """Genera una matriz numpy (N, dimension) de embeddings normalizados."""
        if not textos:
            return np.empty((0, DIMENSION_EMBEDDINGS), dtype=np.float32)

        if self.usar_api and self.client:
            try:
                textos_limpios = [t.replace("\n", " ") for t in textos]
                respuesta = self.client.embeddings.create(
                    input=textos_limpios,
                    model=self.modelo
                )
                vectores = [item.embedding for item in respuesta.data]
                arr = np.array(vectores, dtype=np.float32)
                normas = np.linalg.norm(arr, axis=1, keepdims=True)
                normas[normas == 0] = 1.0
                return arr / normas
            except Exception as e:
                logger.warning(f"Error con API de OpenAI para embeddings: {e}. Usando generador local.")

        # Fallback local determinista
        vectores_locales = [_generar_embedding_local_deterministico(t) for t in textos]
        return np.array(vectores_locales, dtype=np.float32)


generador_embeddings = GeneradorEmbeddings()
