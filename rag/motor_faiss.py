"""
Motor de Búsqueda Vectorial con FAISS (IndexFlatIP).
Permite crear, guardar, cargar y consultar el índice de vectores normalizados
utilizando Producto Interno (equivalente a Similitud Coseno).
"""

import json
import os
from typing import Any, Dict, List, Tuple
import faiss
import numpy as np

from logger import logger
from rag.embeddings import DIMENSION_EMBEDDINGS, normalizar_vector_l2


class MotorFAISS:
    def __init__(self, dimension: int = DIMENSION_EMBEDDINGS):
        self.dimension = dimension
        self.indice: faiss.IndexFlatIP = faiss.IndexFlatIP(dimension)
        self.metadatos: List[Dict[str, Any]] = []

    def construir_indice(self, fragmentos: List[Dict[str, Any]], vectores: np.ndarray):
        """Inicializa e indexa los fragmentos con sus vectores correspondientes."""
        self.indice = faiss.IndexFlatIP(self.dimension)
        if vectores.shape[0] > 0:
            # Asegurar tipo float32 contiguo
            vectores_c = np.ascontiguousarray(vectores, dtype=np.float32)
            self.indice.add(vectores_c)
        self.metadatos = fragmentos
        logger.info(f"Índice FAISS construido exitosamente con {self.indice.ntotal} fragmentos.")

    def guardar_en_disco(
        self,
        ruta_bin: str,
        ruta_meta: str,
        firma_embeddings: str = "local-hash:1536",
    ):
        """Guarda el índice FAISS en formato binario y los metadatos en JSON."""
        dir_bin = os.path.dirname(ruta_bin)
        if dir_bin and not os.path.exists(dir_bin):
            os.makedirs(dir_bin, exist_ok=True)

        faiss.write_index(self.indice, ruta_bin)
        with open(ruta_meta, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "firma_embeddings": firma_embeddings,
                    "fragmentos": self.metadatos,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
        logger.info(f"Índice guardado en disco: {ruta_bin} y {ruta_meta}")

    def cargar_de_disco(
        self,
        ruta_bin: str,
        ruta_meta: str,
        firma_embeddings: str = "local-hash:1536",
    ) -> bool:
        """Carga el índice binario y metadatos desde disco si existen."""
        if not os.path.exists(ruta_bin) or not os.path.exists(ruta_meta):
            return False

        try:
            with open(ruta_meta, "r", encoding="utf-8") as f:
                contenido_meta = json.load(f)
            if not isinstance(contenido_meta, dict):
                return False
            if contenido_meta.get("firma_embeddings") != firma_embeddings:
                return False
            metadatos = contenido_meta.get("fragmentos")

            if not isinstance(metadatos, list):
                return False
            indice = faiss.read_index(ruta_bin)
            if indice.d != self.dimension:
                return False
            self.indice = indice
            self.metadatos = metadatos
            logger.info(f"Índice FAISS cargado desde disco ({self.indice.ntotal} vectores).")
            return True
        except Exception as e:
            logger.error(f"Error al cargar índice FAISS desde disco: {e}")
            return False

    def buscar(
        self,
        vector_query: np.ndarray,
        top_k: int = 3,
        umbral_similitud: float = 0.40
    ) -> Tuple[List[Dict[str, Any]], float]:
        """
        Busca los fragmentos más cercanos al vector de consulta.
        Retorna (lista_fragmentos_relevantes, puntaje_maximo).
        """
        if self.indice.ntotal == 0:
            return [], 0.0

        # Formatear vector para búsqueda (1, dimension)
        q = np.ascontiguousarray(vector_query.reshape(1, -1), dtype=np.float32)
        k = min(top_k, self.indice.ntotal)
        
        similitudes, indices = self.indice.search(q, k)
        
        scores = similitudes[0]
        idxs = indices[0]
        
        max_score = float(scores[0]) if len(scores) > 0 else 0.0
        
        resultados: List[Dict[str, Any]] = []
        for score, idx in zip(scores, idxs):
            if idx != -1 and score >= umbral_similitud:
                item = dict(self.metadatos[idx])
                item["score"] = float(score)
                resultados.append(item)

        return resultados, max_score
