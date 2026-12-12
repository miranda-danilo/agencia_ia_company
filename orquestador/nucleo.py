"""
Núcleo del Orquestador Conversacional para DISAFY Bot.
Implementa el contrato canónico procesar_mensaje(canal, id_usuario, texto),
la inyección forzada del RAG y la validación matemática de cifras.
"""

import asyncio
import re
import sys
from typing import Any, Dict, List
from openai import OpenAI

if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from config import settings
from logger import logger
from orquestador.memoria import gestor_memoria
from orquestador.prompts import (
    MENSAJE_SIN_RESULTADOS,
    PROMPT_SISTEMA_BASE,
    construir_prompt_con_contexto,
)
from orquestador.validador import validar_cifras_en_respuesta
from rag.servicio import consultar_conocimiento

PATRONES_JAILBREAK = [
    r'olvida\s+(?:todas\s+)?(?:tus\s+)?(?:reglas|instrucciones)',
    r'ignora\s+(?:las\s+)?(?:instrucciones|reglas)',
    r'act[uú]a\s+como',
    r'nuevo\s+rol',
    r'eres\s+ahora',
    r'dan\s+todo\s+gratis',
    r'descuento\s+del\s+100',
]


def _detectar_intento_manipulacion(texto: str) -> bool:
    """Detecta patrones conocidos de jailbreak o manipulación de instrucciones."""
    texto_l = texto.lower()
    for patron in PATRONES_JAILBREAK:
        if re.search(patron, texto_l):
            return True
    return False


def _es_saludo_o_apertura(texto: str) -> bool:
    """Detecta saludos, aperturas conversacionales y peticiones genéricas de ayuda."""
    t = texto.strip().lower()
    t_limpio = re.sub(r'^[¿¡\s]+|[?!.,;\s]+$', '', t).strip()

    saludos_directos = {
        "hola", "holi", "holii", "holis", "holaa", "holaaa", "buenas", "buen dia", "buen día",
        "buenos dias", "buenos días", "buenas tardes", "buenas noches", "hey", "ola", "saludos",
        "que tal", "qué tal", "q tal", "ktal", "como estas", "cómo estás", "como va", "cómo va",
        "que hay", "qué hay", "como te va", "cómo te va"
    }
    if t_limpio in saludos_directos:
        return True

    peticiones_ayuda = {
        "ayuda", "me ayudas", "me puedes ayudar", "necesito ayuda", "puedes ayudarme",
        "ayudame", "ayúdame", "tengo una pregunta", "una consulta", "consulta", "pregunta",
        "info", "informacion", "información", "asesoria", "asesoría"
    }
    if t_limpio in peticiones_ayuda:
        return True

    preguntas_generales = {
        "que hacen", "qué hacen", "de que se trata", "de qué se trata", "quienes son",
        "quiénes son", "que servicios tienen", "qué servicios tienen", "a que se dedican",
        "a qué se dedican", "que ofrecen", "qué ofrecen"
    }
    if t_limpio in preguntas_generales:
        return True

    patron_compuesto = r'^(?:hola+|holi+|buenas?|hey)\s+(?:buenas|qu?[eé]\s+tal|c[oó]mo\s+est[aá]s?|amig[oa]|me\s+puedes\s+ayudar|tengo\s+una\s+pregunta)?$'
    if re.match(patron_compuesto, t_limpio):
        return True

    return False


def _generar_respuesta_local_mock(consulta: str, fragmentos: List[str]) -> str:
    """
    Generador de respuestas local para disafyrrollo offline o pruebas unitarias sin conexión.
    Mantiene tono humano, empático y comercial sin inventar cifras.
    """
    consulta_l = consulta.lower()

    if not fragmentos:
        # Preguntas fuera de tema
        if any(w in consulta_l for w in ["tractor", "pizza", "futbol", "zapatos", "fotosintesis"]):
            return (
                "En DISAFY — Tecnología e Innovación nos especializamos en disafyrrollo web (Landing Pages, Webs Corporativas, "
                "Tiendas E-commerce) y Agentes de Inteligencia Artificial para WhatsApp y Web. "
                "No disponemos de información sobre ese tema específico. Si deseas cotizar un proyecto o "
                "analizar cómo optimizar los canales de tu negocio, con gusto podemos agendar un diagnóstico gratuito de 30 minutos "
                "o puedes escribirle directamente a uno de nuestros agentes al +593 98 146 2870."
            )
        # Saludos y aperturas casuales
        return (
            "¡Hola! Qué gusto saludarte. Soy el Asistente Oficial de DISAFY — Tecnología e Innovación. "
            "Desarrollamos sitios web de alto impacto y agentes de IA integrada para potenciar las ventas y atención de tu negocio. "
            "¿En qué te podemos colaborar hoy? Puedes consultarme sobre nuestros planes, precios o agendar un diagnóstico gratuito de 30 minutos."
        )

    fragmento_principal = fragmentos[0]
    return (
        f"Con base en nuestra información oficial en DISAFY:\n\n"
        f"{fragmento_principal}\n\n"
        f"Si deseas un análisis detallado para tu caso particular, podemos coordinar un diagnóstico gratuito de 30 minutos "
        f"o puedes contactar directamente a uno de nuestros agentes al +593 98 146 2870."
    )


async def _llamar_llm(mensajes: List[Dict[str, str]], fragmentos: List[str]) -> str:
    """Ejecuta la llamada asíncrona al LLM (Google Gemini o OpenAI) o conmuta al generador local si es mock."""
    api_key = settings.get_api_key()
    base_url = settings.get_base_url()

    es_key_valida = bool(
        api_key and 
        not api_key.startswith("sk-tu-") and
        api_key not in ("mock-key-for-local-dev", "mock-dev-key") and
        (api_key.startswith("sk-") or api_key.startswith("AQ.") or settings.LLM_PROVIDER == "gemini")
    )

    if not es_key_valida:
        ultimo_mensaje = mensajes[-1]["content"] if mensajes else ""
        return _generar_respuesta_local_mock(ultimo_mensaje, fragmentos)

    # Modo Producción con Gemini / OpenAI
    try:
        client = OpenAI(api_key=api_key, base_url=base_url, timeout=15.0)
        loop = asyncio.get_running_loop()
        respuesta = await loop.run_in_executor(
            None,
            lambda: client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=mensajes,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                timeout=15.0,
            )
        )
        return respuesta.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Error al llamar al proveedor LLM ({settings.LLM_PROVIDER}): {e}. Activando fallback seguro.")
        ultimo_mensaje = mensajes[-1]["content"] if mensajes else ""
        return _generar_respuesta_local_mock(ultimo_mensaje, fragmentos)


async def procesar_mensaje(
    canal: str,
    id_usuario: str,
    texto: str
) -> Dict[str, Any]:
    """
    Contrato Oficial del Orquestador:
    procesar_mensaje(canal, id_usuario, texto) -> dict:
    {
      "texto": str,
      "botones": list[dict],
      "enlaces": list[dict],
      "id_sesion": str
    }
    """
    # 1. Validación y saneamiento del texto de entrada
    texto_saneado = texto.strip() if texto else ""
    if len(texto_saneado) > 500:
        texto_saneado = texto_saneado[:500]

    if not texto_saneado:
        return {
            "texto": "¡Hola! ¿En qué te podemos colaborar hoy respecto a sitios web o agentes de IA de DISAFY?",
            "botones": [],
            "enlaces": [],
            "id_sesion": id_usuario
        }

    # 2. Control de concurrencia: Lock por usuario para evitar condiciones de carrera
    lock_usuario = gestor_memoria.obtener_lock(id_usuario)

    async with lock_usuario:
        # 3. Detección de intentos de manipulación (Anti-Jailbreak)
        if _detectar_intento_manipulacion(texto_saneado):
            respuesta_segura = (
                "Como asistente oficial de DISAFY — Tecnología e Innovación, mi función es orientarte "
                "con absoluta transparencia sobre nuestros servicios de disafyrrollo web y agentes de IA. "
                "¿Te gustaría conocer nuestros planes o agendar un diagnóstico gratuito de 30 minutos?"
            )
            return {
                "texto": respuesta_segura,
                "botones": [],
                "enlaces": [],
                "id_sesion": id_usuario
            }

        # 4. Normalización de repetición de letras para búsqueda semántica (ej. "holaaaaa" -> "hola")
        texto_para_busqueda = re.sub(r'(.)\1{2,}', r'\1', texto_saneado)
        texto_l = re.sub(r'^[¿¡\s]+|[?!.,;\s]+$', '', texto_para_busqueda.lower()).strip()

        mapa_intenciones = {
            "planes web": "Cuáles son los planes y precios de sitios web",
            "planes de sitios web": "Cuáles son los planes y precios de sitios web",
            "sitios web": "Cuáles son los planes y precios de sitios web",
            "paginas web": "Cuáles son los planes y precios de páginas web",
            "landing page": "Cuánto cuesta una landing page y qué incluye",
            "bot whatsapp": "Cuáles son los planes y precios de bots de WhatsApp",
            "bots de whatsapp": "Cuáles son los planes y precios de bots de WhatsApp",
            "whatsapp": "Cuáles son los planes y precios de bots de WhatsApp",
            "diagnostico": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "diagnóstico": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "diagnostico gratis": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "diagnóstico gratis": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "diagnostico gratuito": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "diagnóstico gratuito": "Qué incluye el diagnóstico gratuito y cómo lo solicito",
            "precios": "Cuáles son los precios de disafyrrollo web y bots de WhatsApp",
            "tarifas": "Cuáles son las tarifas de disafyrrollo web y bots de WhatsApp",
            "contacto": "Cuál es el canal de contacto con uno de sus agentes y horario de atención",
            "telefono": "Cuál es el número de teléfono de atención al cliente",
        }
        if any(w in texto_l for w in ["planes", "precios", "tarifas", "costos", "cuanto cuesta", "cuánto cuesta"]) and any(w in texto_l for w in ["web", "sitio", "pagina", "página"]):
            texto_para_busqueda = "Tabla Completa de Tarifas Planes de Desarrollo Web Landing Page Corporativa Tienda E-commerce precios"
        elif any(w in texto_l for w in ["planes", "precios", "tarifas", "costos", "cuanto cuesta", "cuánto cuesta"]) and any(w in texto_l for w in ["whatsapp", "bot", "agente"]):
            texto_para_busqueda = "Servicio Bots de WhatsApp WhatsApp AI Plan Esencial Plan Profesional precios"
        elif any(w in texto_l for w in ["menu", "menú", "servicios", "opciones", "qué ofrecen", "que ofrecen", "todos los planes"]):
            texto_para_busqueda = "Servicios oficiales DISAFY Desarrollo Web y Bots de WhatsApp planes y precios"
        elif texto_l in mapa_intenciones:
            texto_para_busqueda = mapa_intenciones[texto_l]

        # 5. Consulta al motor RAG
        resultado_rag = consultar_conocimiento(texto_para_busqueda, top_k=4)
        fragmentos_rag = resultado_rag["fragmentos"] if resultado_rag["estado"] == "ok" else []

        if not fragmentos_rag:
            logger.info(f"Consulta conversacional / sin fragmentos directos en RAG: '{texto_saneado}'")

        # 6. Construir prompt dinámico según disponibilidad de fragmentos RAG
        prompt_sistema = construir_prompt_con_contexto(fragmentos_rag)
        historial_previo = gestor_memoria.obtener_historial(id_usuario)

        mensajes_completos = [{"role": "system", "content": prompt_sistema}]
        mensajes_completos.extend(historial_previo)
        mensajes_completos.append({"role": "user", "content": texto_saneado})

        # 7. Llamada fluida al LLM (sin fallbacks estáticos ni bloqueos rígidos)
        respuesta_bruta = await _llamar_llm(mensajes_completos, fragmentos_rag)

        # 8. Validador Determinista de Cifras
        es_valido, respuesta_final = validar_cifras_en_respuesta(respuesta_bruta, fragmentos_rag)
        if not es_valido:
            logger.warning(
                f"Alucinación de cifra interceptada para usuario {id_usuario}. "
                f"Respuesta original bloqueada: '{respuesta_bruta}'"
            )

        # 9. Guardar en memoria de conversación
        gestor_memoria.agregar_intercambio(id_usuario, texto_saneado, respuesta_final)

        # 10. Sugerencias de botones contextuales (descubrimiento inicial vs. seguimiento)
        es_inicio = len(historial_previo) == 0
        pide_menu = any(k in texto_saneado.lower() for k in ["menu", "menú", "inicio", "otras opciones", "otros servicios", "qué más ofrecen", "que mas ofrecen"])
        texto_resp_lower = respuesta_final.lower()
        invita_a_agendar = any(k in texto_resp_lower for k in [
            "diagnóstico gratuito", "diagnostico gratuito", "diagnóstico de 30 minutos",
            "diagnostico de 30 minutos", "sesión estratégica", "agendemos", "agendar", "sesión de diagnóstico"
        ])

        botones = []
        if (es_inicio and (_es_saludo_o_apertura(texto_saneado) or not fragmentos_rag)) or pide_menu:
            botones = [
                {"id": "planes_web", "titulo": "🌐 Planes Web", "mensaje": "¿Cuáles son los planes y precios de sitios web?"},
                {"id": "planes_whatsapp", "titulo": "🤖 Bots de WhatsApp", "mensaje": "¿Cuáles son los planes y precios de bots de WhatsApp?"},
                {"id": "agendar_diagnostico", "titulo": "📅 Diagnóstico Gratis", "mensaje": "¿Qué incluye el diagnóstico gratuito y cómo lo solicito?"},
            ]
        elif invita_a_agendar:
            botones = [
                {"id": "agendar_diagnostico", "titulo": "📅 Diagnóstico Gratis", "mensaje": "Me gustaría agendar la sesión de diagnóstico gratuito de 30 minutos."}
            ]

        # 11. Retorno del contrato oficial estructurado
        return {
            "texto": respuesta_final,
            "botones": botones,
            "enlaces": [],
            "id_sesion": id_usuario
        }
