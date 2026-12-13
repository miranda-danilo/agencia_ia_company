"""
Pruebas para el Adaptador Web (POST /api/chat).
"""

from fastapi.testclient import TestClient
import adaptadores.web.rutas as rutas
from main import app

client = TestClient(app)


def test_endpoint_chat_web_primera_sesion():
    """Verifica que el endpoint genere un id_sesion válido y responda el contrato estructurado."""
    payload = {
        "mensaje": "¿Cuánto cuesta el bot de WhatsApp?",
        "id_sesion": None
    }
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert "texto" in data
    assert "botones" in data
    assert "enlaces" in data
    assert "id_sesion" in data
    assert data["id_sesion"].startswith("web-")
    assert "$49" in data["texto"] or "49" in data["texto"]


def test_endpoint_chat_web_sesion_existente():
    """Verifica que el endpoint respete un id_sesion previo."""
    id_existente = "web-test-session-12345"
    payload = {
        "mensaje": "¿Qué garantía ofrecen?",
        "id_sesion": id_existente
    }
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["id_sesion"] == id_existente
    assert len(data["texto"]) > 10


def test_endpoint_chat_web_validacion_largo_maximo():
    """Verifica que un mensaje excesivo sea rechazado con 422 Unprocessable Entity."""
    payload = {
        "mensaje": "A" * 501,
        "id_sesion": None
    }
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 422


def test_endpoint_chat_web_limita_solicitudes_por_cliente(monkeypatch):
    async def respuesta_falsa(**kwargs):
        return {"texto": "Respuesta de prueba", "botones": [], "enlaces": []}

    monkeypatch.setattr(rutas, "_MAX_SOLICITUDES_CHAT_POR_VENTANA", 1)
    monkeypatch.setattr(rutas, "_solicitudes_chat", {})
    monkeypatch.setattr(rutas, "procesar_mensaje", respuesta_falsa)

    payload = {"mensaje": "Hola"}
    assert client.post("/api/chat", json=payload).status_code == 200
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 429


def test_endpoint_chat_web_error_muestra_un_solo_telefono(monkeypatch):
    async def respuesta_fallida(**kwargs):
        raise RuntimeError("error de prueba")

    monkeypatch.setattr(rutas, "procesar_mensaje", respuesta_fallida)
    response = client.post("/api/chat", json={"mensaje": "Hola"})

    assert response.status_code == 200
    assert "+593 98 146 2870" in response.json()["texto"]
    assert "+593 97 889 5693" not in response.json()["texto"]
