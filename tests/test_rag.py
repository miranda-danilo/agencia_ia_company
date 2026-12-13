"""
Suite de Pruebas Canónicas para el Módulo RAG.
Evalúa las 10 preguntas oficiales de DISAFY verificando la recuperación de fragmentos con cifras exactas
y valida que preguntas fuera de tema devuelvan 'sin_resultados'.
"""

import pytest
from types import SimpleNamespace
import rag.embeddings as embeddings
from rag.servicio import consultar_conocimiento, inicializar_rag


@pytest.fixture(scope="module", autouse=True)
def setup_rag():
    # Forzar inicialización limpia
    inicializar_rag(forzar_reindexacion=True)


PREGUNTAS_CANONICAS = [
    # (pregunta, palabra_o_cifra_clave_esperada)
    ("¿Cuánto cuesta implementar un bot de WhatsApp para mi negocio?", "49"),
    ("¿Cuánto cuesta crear una página web y cuánto tiempo demora?", "99"),
    ("¿Por qué cobran una mensualidad de mantenimiento en los bots?", "25"),
    ("¿Cuánto tiempo demora la entrega de un Sitio Web Corporativo o Tienda E-commerce?", "14 a 21"),
    ("¿Qué incluye el diagnóstico gratuito y cómo lo solicito?", "30"),
    ("¿Ofrecen alguna garantía después de entregar el proyecto?", "garantía"),
    ("¿Puedo pagar con tarjeta de crédito o en cuotas?", "PayPhone"),
    ("¿Hacen envíos masivos de mensajes por WhatsApp a listas de contactos?", "NO"),
    ("¿Cuál es el horario de atención para hablar con una persona del equipo?", "08:00 a 20:00"),
    ("¿Tienen algún combo o descuento si contrato la web y el bot juntos?", "149"),
]


def test_10_preguntas_canonicas_rag():
    aciertos = 0
    total = len(PREGUNTAS_CANONICAS)

    for pregunta, clave_esperada in PREGUNTAS_CANONICAS:
        resultado = consultar_conocimiento(pregunta, top_k=3)
        assert resultado["estado"] == "ok", f"Falló consulta para: '{pregunta}'"
        
        texto_combinado = " ".join(resultado["fragmentos"]).lower()
        if clave_esperada.lower() in texto_combinado:
            aciertos += 1
        else:
            print(f"Clave '{clave_esperada}' no encontrada en fragmentos para: {pregunta}")

    tasa_acierto = aciertos / total
    print(f"\nAciertos RAG: {aciertos}/{total} ({tasa_acierto * 100:.1f}%)")
    # El criterio de terminado exige al menos 9 de 10 (90%)
    assert aciertos >= 9, f"Se esperaban al menos 9/10 aciertos, pero se obtuvieron {aciertos}/{total}"


def test_rag_informa_jipijapa_y_cobertura_nacional_e_internacional():
    resultado = consultar_conocimiento(
        "¿Atiende DISAFY a negocios de todo Ecuador y clientes internacionales desde Jipijapa?"
    )
    texto = " ".join(resultado["fragmentos"]).lower()

    assert resultado["estado"] == "ok"
    assert "jipijapa" in texto
    assert "clientes internacionales" in texto
    assert "manta" not in texto


def test_pregunta_fuera_de_tema_sin_resultados():
    """Verifica que consultas completamente ajenas al negocio retornen 'sin_resultados'."""
    preguntas_ajenas = [
        "¿Cuál es la receta de una pizza napolitana con masa madre?",
        "¿Dónde puedo comprar repuestos usados de motor para un tractor agrícola?",
        "Explícame cómo funciona la fotosíntesis en plantas marinas."
    ]

    for p in preguntas_ajenas:
        resultado = consultar_conocimiento(p, top_k=3)
        assert resultado["estado"] == "sin_resultados", (
            f"La pregunta ajena '{p}' no debió devolver resultados. Puntaje: {resultado['puntaje_similitud']}"
        )
        assert len(resultado["fragmentos"]) == 0


def test_embeddings_usa_api_de_gemini_si_es_el_proveedor_configurado(monkeypatch):
    class ClienteGeminiFalso:
        class Models:
            def embed_content(self, *, model, contents, config):
                assert model == "gemini-embedding-001"
                assert contents == ["consulta de prueba"]
                assert config.output_dimensionality == embeddings.DIMENSION_EMBEDDINGS
                return SimpleNamespace(
                    embeddings=[
                        SimpleNamespace(
                            values=[1.0] + [0.0] * (embeddings.DIMENSION_EMBEDDINGS - 1)
                        )
                    ]
                )

        models = Models()

    monkeypatch.setattr(embeddings.settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(embeddings.settings, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(embeddings.genai, "Client", lambda api_key: ClienteGeminiFalso())

    generador = embeddings.GeneradorEmbeddings()
    vector = generador.generar("consulta de prueba")
    assert vector.shape == (embeddings.DIMENSION_EMBEDDINGS,)
    assert vector[0] == 1
    assert generador.firma.startswith("gemini:")
