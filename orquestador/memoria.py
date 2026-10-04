"""
Módulo de Gestión de Memoria y Concurrencia en RAM para el Orquestador.
Mantiene una ventana deslizante de los últimos 6 mensajes por sesión
y locks asíncronos para evitar colisiones ante mensajes concurrentes del mismo usuario.
"""

import asyncio
from typing import Dict, List, Any


class GestorMemoriaSesion:
    def __init__(self, max_historial: int = 6):
        self.max_historial = max_historial
        self._historiales: Dict[str, List[Dict[str, str]]] = {}
        self._locks: Dict[str, asyncio.Lock] = {}

    def obtener_lock(self, id_usuario: str) -> asyncio.Lock:
        """Obtiene o crea un Lock específico para la conversación del usuario."""
        if id_usuario not in self._locks:
            self._locks[id_usuario] = asyncio.Lock()
        return self._locks[id_usuario]

    def obtener_historial(self, id_usuario: str) -> List[Dict[str, str]]:
        """Retorna la lista de mensajes recientes [{"role": "user", "content": ...}, ...]."""
        return self._historiales.get(id_usuario, [])

    def agregar_intercambio(self, id_usuario: str, mensaje_usuario: str, respuesta_asistente: str):
        """Agrega el turno de conversación y recorta a la ventana máxima permitida."""
        if id_usuario not in self._historiales:
            self._historiales[id_usuario] = []

        self._historiales[id_usuario].append({"role": "user", "content": mensaje_usuario})
        self._historiales[id_usuario].append({"role": "assistant", "content": respuesta_asistente})

        # Mantener solo los últimos max_historial mensajes
        if len(self._historiales[id_usuario]) > self.max_historial:
            self._historiales[id_usuario] = self._historiales[id_usuario][-self.max_historial:]

    def limpiar_sesion(self, id_usuario: str):
        """Limpia el historial de una sesión."""
        self._historiales.pop(id_usuario, None)
        self._locks.pop(id_usuario, None)


gestor_memoria = GestorMemoriaSesion()
