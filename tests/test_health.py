import json
from pathlib import Path

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["negocio"] == "DISAFY"
    assert "zona_horaria" in data


def test_cors_restringe_origenes_no_configurados():
    response = client.options(
        "/api/chat",
        headers={
            "Origin": "https://sitio-ajeno.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_vercel_reescribe_las_paginas_legales_sin_extension():
    vercel_config = json.loads(
        (Path(__file__).resolve().parents[1] / "vercel.json").read_text(encoding="utf-8")
    )
    rewrites = {
        regla["source"]: regla["destination"]
        for regla in vercel_config["rewrites"]
    }

    assert rewrites["/politica-de-privacidad"] == "/politica-de-privacidad.html"
    assert rewrites["/politica-de-cookies"] == "/politica-de-cookies.html"
    assert rewrites["/terminos-y-condiciones"] == "/terminos-y-condiciones.html"
