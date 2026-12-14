from pathlib import Path

from fastapi.testclient import TestClient
from main import app
from scripts.build_pages import build_pages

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


def test_cors_permite_origen_cloudflare_pages():
    response = client.options(
        "/api/chat",
        headers={
            "Origin": "https://disafy.pages.dev",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://disafy.pages.dev"


def test_cloudflare_pages_publica_paginas_legales_y_reenvia_api():
    root = Path(__file__).resolve().parents[1]
    redirects = {
        fields[0]: fields[1:]
        for line in (root / "_redirects").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
        for fields in [line.split()]
    }

    assert redirects["/api/*"] == ["https://empresapatito.duckdns.org/api/:splat", "200"]
    assert redirects["/privacidad"] == ["/politica-de-privacidad", "301"]
    assert redirects["/cookies"] == ["/politica-de-cookies", "301"]
    assert redirects["/terminos"] == ["/terminos-y-condiciones", "301"]
    headers = (root / "_headers").read_text(encoding="utf-8")
    assert "X-Content-Type-Options: nosniff" in headers
    assert "X-Frame-Options: SAMEORIGIN" in headers
    assert all(
        (root / pagina).is_file()
        for pagina in (
            "terminos-y-condiciones.html",
            "politica-de-privacidad.html",
            "politica-de-cookies.html",
        )
    )


def test_build_de_pages_solo_incluye_archivos_publicos(tmp_path):
    output_dir = tmp_path / "dist"
    build_pages(output_dir)

    assert (output_dir / "index.html").is_file()
    assert (output_dir / "_redirects").is_file()
    assert (output_dir / "_headers").is_file()
    assert (output_dir / "assets/videos/demo-landing.webp").is_file()
    assert (output_dir / "favicon-16x16.png").is_file()
    assert (output_dir / "favicon-32x32.png").is_file()
    assert (output_dir / "apple-touch-icon.png").is_file()
    assert (output_dir / "site.webmanifest").is_file()
    assert (output_dir / "android-chrome-512x512.png").is_file()
    assert not (output_dir / "main.py").exists()
    assert not (output_dir / "requirements.txt").exists()
    assert not (output_dir / "tests").exists()
