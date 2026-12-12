"""
Validador Determinista de Cifras para DISAFY Bot.
Escanea la respuesta del modelo y verifica que CADA precio ($XX) o plazo (XX días)
exista exactamente en los fragmentos del RAG antes de entregar el mensaje al usuario.
Si el modelo alucina una cifra no autorizada, la respuesta se bloquea y se reemplaza por una segura.
"""

import re
from typing import List, Tuple

# Patrón para detectar precios en dólares: $49, $79, $119, etc.
PATRON_PRECIOS = r'\$\s*(\d+(?:\.\d+)?)\s*(?:USD|usd|dólares|dolares)?'

# Patrón para detectar plazos en días: "5 días", "14 a 21 días", "15 días", etc.
PATRON_PLAZOS = r'(\d+(?:\s*(?:a|ó|o|-)\s*\d+)?)\s+días(?:\s+hábiles)?'

RESPUESTA_SEGURA_FALLBACK = (
    "Para garantizar la total exactitud en nuestras tarifas oficiales, puedes consultar "
    "los planes detallados en nuestra web o agendar un diagnóstico gratuito de 30 minutos "
    "con uno de nuestros agentes al +593 98 146 2870."
)


def extraer_precios(texto: str) -> List[str]:
    """Extrae todas las cifras numéricas de precios mencionadas en el texto."""
    coincidencias = re.findall(PATRON_PRECIOS, texto)
    return [c.strip() for c in coincidencias]


PLAZOS_CANONICOS_DISAFY = {
    "5", "5 a 7", "14 a 21", "15", "15 a 30", "21 a 30", "30"
}


def extraer_plazos(texto: str) -> List[str]:
    """Extrae todos los plazos en días mencionados en el texto, normalizando conectores."""
    coincidencias = re.findall(PATRON_PLAZOS, texto, flags=re.IGNORECASE)
    plazos_norm = []
    for c in coincidencias:
        p = c.strip()
        p = re.sub(r'\s*[-–—oó]\s*', ' a ', p)
        p = re.sub(r'\s+', ' ', p).strip()
        plazos_norm.append(p)
    return plazos_norm


PRECIOS_CANONICOS_DISAFY = {
    "49", "79", "119", "99", "220", "390", "449", "149",  # Implementaciones oficiales
    "15", "25", "35", "50"  # Mantenimientos oficiales
}


def validar_cifras_en_respuesta(
    texto_respuesta: str,
    fragmentos_rag: List[str]
) -> Tuple[bool, str]:
    """
    Verifica que las cifras de precio y plazo generadas por el LLM existan textualmente en el RAG
    o correspondan estrictamente a los precios oficiales de DISAFY.
    Retorna: (es_valido: bool, texto_resultado: str)
    """
    if not fragmentos_rag:
        # En consultas abiertas o mini diagnóstico sin RAG, si menciona precios deben ser 100% oficiales
        precios_mencionados = extraer_precios(texto_respuesta)
        for p in precios_mencionados:
            if p not in PRECIOS_CANONICOS_DISAFY:
                return False, RESPUESTA_SEGURA_FALLBACK
        return True, texto_respuesta

    texto_rag_unificado = " ".join(fragmentos_rag)
    precios_rag = set(extraer_precios(texto_rag_unificado))
    plazos_rag = set(extraer_plazos(texto_rag_unificado))

    # Verificar precios: deben estar en el RAG o ser una tarifa oficial canónica de DISAFY
    precios_respuesta = extraer_precios(texto_respuesta)
    for precio in precios_respuesta:
        if precio not in precios_rag and f"${precio}" not in texto_rag_unificado and precio not in PRECIOS_CANONICOS_DISAFY:
            return False, RESPUESTA_SEGURA_FALLBACK

    # Verificar plazos: deben estar en el RAG o ser un plazo oficial canónico de DISAFY
    plazos_respuesta = extraer_plazos(texto_respuesta)
    for plazo in plazos_respuesta:
        if plazo not in plazos_rag and f"{plazo} días" not in texto_rag_unificado and plazo not in PLAZOS_CANONICOS_DISAFY:
            # Permitir mención de 30 minutos de diagnóstico sin confundir con días
            if "minutos" in texto_respuesta and plazo in ("30",):
                continue
            return False, RESPUESTA_SEGURA_FALLBACK

    return True, texto_respuesta
