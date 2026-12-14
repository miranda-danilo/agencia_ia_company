import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from html.parser import HTMLParser

from negocio.disafy.datos_negocio import DATOS_NEGOCIO

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "index.html"


def test_landing_tiene_metadatos_y_datos_estructurados_seo_geo():
    html = LANDING.read_text(encoding="utf-8")
    json_ld = re.search(
        r'<script type="application/ld\+json">(.*?)</script>',
        html,
        re.DOTALL,
    )
    assert json_ld is not None
    schema = json.loads(json_ld.group(1))
    tipos = {item["@type"]: item for item in schema["@graph"]}

    canonical_match = re.search(r'<link rel="canonical" href="(https://[^"]+)">', html)
    assert canonical_match is not None
    assert canonical_match.group(1) == "https://disafy.pages.dev/"
    assert '<meta name="robots" content="index,follow,max-image-preview:large">' in html
    assert 'property="og:title"' in html
    assert 'name="twitter:card"' in html
    assert tipos["Organization"]["address"]["addressLocality"] == "Jipijapa"
    assert tipos["Organization"]["areaServed"] == ["Ecuador", "Clientes internacionales"]
    assert "Manta" not in html
    assert "Jipijapa" in DATOS_NEGOCIO["ubicacion"]
    assert "clientes internacionales" in DATOS_NEGOCIO["ubicacion"]
    assert tipos["Organization"]["contactPoint"]["hoursAvailable"]["opens"] == "08:00"
    faq_questions = tipos["FAQPage"]["mainEntity"]
    assert len(faq_questions) == 7
    assert all(f'<span>{question["name"]}</span>' in html for question in faq_questions)


def test_logos_principales_estan_presentes_en_landing_y_paginas_legales():
    public_pages = (
        "index.html",
        "politica-de-cookies.html",
        "politica-de-privacidad.html",
        "terminos-y-condiciones.html",
    )
    combined_html = "\n".join(
        (ROOT / page).read_text(encoding="utf-8") for page in public_pages
    )

    assert "assets/disafy/disafy-origin.png" in combined_html
    assert "assets/disafy/disafy-white.png" in combined_html
    assert "assets/disafy/disafy-transparente.png" not in combined_html
    assert "assets/disafy/disafy-blanco.png" not in combined_html
    assert "assets/disafy/disafy-icon.png" not in combined_html
    assert "assets/disafy/disafy-icon-white.png" not in combined_html
    assert (ROOT / "assets/disafy/disafy-origin.png").is_file()
    assert (ROOT / "assets/disafy/disafy-white.png").is_file()


def test_favicons_y_manifest_se_publican_en_todas_las_paginas():
    public_pages = (
        "index.html",
        "politica-de-cookies.html",
        "politica-de-privacidad.html",
        "terminos-y-condiciones.html",
    )
    expected_links = (
        'href="/favicon-16x16.png"',
        'href="/favicon-32x32.png"',
        'href="/apple-touch-icon.png"',
        'href="/site.webmanifest"',
    )

    for page in public_pages:
        html = (ROOT / page).read_text(encoding="utf-8")
        assert all(link in html for link in expected_links)

    manifest = json.loads((ROOT / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifest["name"] == "DISAFY"
    assert manifest["short_name"] == "DISAFY"


def test_landing_elimina_bloque_repetido_y_desglose_del_nombre():
    html = LANDING.read_text(encoding="utf-8")

    assert "Tres formas de resolver lo que hoy te quita tiempo" not in html
    assert "ADN y Significado de la Marca" not in html
    assert "Casos de Éxito · Antes y Después" not in html
    assert "+42% de citas agendadas" not in html
    assert 'id="precios"' in html
    assert 'href="#servicios"' not in html
    assert "Hosting y mantenimiento: $15 USD/mes." in html
    assert "Hosting y mantenimiento: $25 USD/mes." in html
    assert "Hosting y mantenimiento: $35 USD/mes." in html


def test_sitemap_y_robots_publican_rutas_indexables():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")

    sitemap_urls = re.findall(r"<loc>(https://[^<]+)</loc>", sitemap)
    sitemap_origin = urlsplit(sitemap_urls[0]).netloc
    assert sitemap_origin == "disafy.pages.dev"
    assert urlsplit(sitemap_urls[0]).path == "/"
    assert f"https://{sitemap_origin}/politica-de-privacidad" in sitemap_urls
    assert f"https://{sitemap_origin}/politica-de-cookies" in sitemap_urls
    assert f"https://{sitemap_origin}/terminos-y-condiciones" in sitemap_urls
    assert f"Sitemap: https://{sitemap_origin}/sitemap.xml" in robots


def test_landing_tiene_un_solo_h1_y_estructura_main():
    class MarkupParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.h1_count = 0
            self.main_count = 0

        def handle_starttag(self, tag, attrs):
            if tag == "h1":
                self.h1_count += 1
            elif tag == "main":
                self.main_count += 1

    parser = MarkupParser()
    parser.feed(LANDING.read_text(encoding="utf-8"))

    assert parser.h1_count == 1
    assert parser.main_count == 1


def test_controles_de_chat_y_filtros_exponen_nombres_y_estados_accesibles():
    html = LANDING.read_text(encoding="utf-8")

    assert 'id="aura-chat-input" aria-label="Escribe tu consulta"' in html
    assert 'id="aura-chat-body" role="log" aria-live="polite"' in html
    assert 'class="pricing-tabs" role="group" aria-label="Filtrar planes"' in html
    assert 'class="pricing-tab active" type="button" aria-pressed="true"' in html
    assert 'class="flow-playback-toggle"' in html
    assert 'id="bot-launcher" role="button"' not in html
    assert 'class="bot-launcher-text-bubble" id="bot-launcher-bubble" aria-label=' in html
