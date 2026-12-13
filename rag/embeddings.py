"""
Módulo de Embeddings para DISAFY Bot.
Genera vectores normalizados L2 (dimensión 1536) utilizando text-embedding-3-small de OpenAI.
Incluye un motor determinista local para desarrollo sin API key o pruebas offline.
"""

import hashlib
import re
import unicodedata
from typing import List
import numpy as np
from openai import OpenAI
from google import genai
from google.genai import types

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
    permitiendo pruebas y desarrollo sin necesidad de conexión activa al proveedor de IA.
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
        proveedor = settings.LLM_PROVIDER.lower()
        self.api_key = settings.get_api_key()
        self.modelo = (
            settings.GEMINI_EMBEDDING_MODEL
            if proveedor == "gemini"
            else settings.EMBEDDING_MODEL
        )
        self.usar_gemini = bool(proveedor == "gemini" and self.api_key)
        self.usar_openai = bool(
            proveedor == "openai"
            and self.api_key
            and self.api_key.startswith("sk-")
            and self.api_key not in ("mock-key-for-local-dev", "mock-dev-key")
        )
        self.google_client = genai.Client(api_key=self.api_key) if self.usar_gemini else None
        self.client = OpenAI(api_key=self.api_key) if self.usar_openai else None
        if self.usar_gemini:
            self.firma = f"gemini:{self.modelo}:{DIMENSION_EMBEDDINGS}"
        elif self.usar_openai:
            self.firma = f"openai:{self.modelo}:{DIMENSION_EMBEDDINGS}"
        else:
            self.firma = f"local-hash:{DIMENSION_EMBEDDINGS}"

    def generar(self, texto: str) -> np.ndarray:
        """Genera el embedding normalizado para un solo texto."""
        return self.generar_lote([texto])[0]

    def generar_lote(self, textos: List[str]) -> np.ndarray:
        """Genera una matriz numpy (N, dimension) de embeddings normalizados."""
        if not textos:
            return np.empty((0, DIMENSION_EMBEDDINGS), dtype=np.float32)

        if self.usar_gemini and self.google_client:
            try:
                textos_limpios = [texto.replace("\n", " ") for texto in textos]
                respuesta = self.google_client.models.embed_content(
                    model=self.modelo,
                    contents=textos_limpios,
                    config=types.EmbedContentConfig(
                        output_dimensionality=DIMENSION_EMBEDDINGS
                    ),
                )
                vectores = [item.values for item in respuesta.embeddings]
                arr = np.asarray(vectores, dtype=np.float32)
                normas = np.linalg.norm(arr, axis=1, keepdims=True)
                normas[normas == 0] = 1.0
                return arr / normas
            except Exception as e:
                logger.error(f"Error con API de Gemini para embeddings: {e}")
                raise

        if self.usar_openai and self.client:
            try:
                textos_limpios = [texto.replace("\n", " ") for texto in textos]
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
                logger.error(f"Error con API de OpenAI para embeddings: {e}")
                raise

        # Fallback local determinista
        vectores_locales = [_generar_embedding_local_deterministico(t) for t in textos]
        return np.array(vectores_locales, dtype=np.float32)


generador_embeddings = GeneradorEmbeddings()
