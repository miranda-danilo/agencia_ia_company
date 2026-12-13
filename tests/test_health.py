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


def test_vercel_publica_paginas_legales_con_urls_limpias():
    vercel_config = json.loads(
        (Path(__file__).resolve().parents[1] / "vercel.json").read_text(encoding="utf-8")
    )
    root = Path(__file__).resolve().parents[1]
    rewrites = {regla["source"]: regla["destination"] for regla in vercel_config["rewrites"]}
    redirects = {regla["source"]: regla["destination"] for regla in vercel_config["redirects"]}
    header_values = {
        header["key"]: header["value"]
        for rule in vercel_config["headers"]
        for header in rule["headers"]
    }

    assert vercel_config["framework"] is None
    assert vercel_config["cleanUrls"] is True
    assert "/api/(.*)" in rewrites
    assert rewrites["/api/(.*)"] == "https://empresapatito.duckdns.org/api/$1"
    assert not {
        "/politica-de-privacidad",
        "/politica-de-cookies",
        "/terminos-y-condiciones",
    }.intersection(rewrites)
    assert redirects["/privacidad"] == "/politica-de-privacidad"
    assert redirects["/cookies"] == "/politica-de-cookies"
    assert redirects["/terminos"] == "/terminos-y-condiciones"
    assert header_values["X-Content-Type-Options"] == "nosniff"
    assert header_values["X-Frame-Options"] == "DENY"
    assert all(
        (root / pagina).is_file()
        for pagina in (
            "terminos-y-condiciones.html",
            "politica-de-privacidad.html",
            "politica-de-cookies.html",
        )
    )
