import json
import re
from pathlib import Path

from html.parser import HTMLParser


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

    assert '<link rel="canonical" href="https://disafy.vercel.app/">' in html
    assert '<meta name="robots" content="index,follow,max-image-preview:large">' in html
    assert 'property="og:title"' in html
    assert 'name="twitter:card"' in html
    assert tipos["Organization"]["address"]["addressLocality"] == "Manta"
    assert tipos["Organization"]["contactPoint"]["hoursAvailable"]["opens"] == "08:00"
    faq_questions = tipos["FAQPage"]["mainEntity"]
    assert len(faq_questions) == 7
    assert all(f'<span>{question["name"]}</span>' in html for question in faq_questions)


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

    assert "https://disafy.vercel.app/" in sitemap
    assert "https://disafy.vercel.app/politica-de-privacidad" in sitemap
    assert "Sitemap: https://disafy.vercel.app/sitemap.xml" in robots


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
