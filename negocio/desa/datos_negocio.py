"""
Datos canónicos de DISA — Tecnología e Innovación.
"""

from typing import Any, Dict

DATOS_NEGOCIO: Dict[str, Any] = {
    "nombre_comercial": "DISA — Tecnología e Innovación",
    "razon_social": "DISA — Tecnología e Innovación",
    "ubicacion": "Ecuador (Manabí / Manta)",
    "zona_horaria": "America/Guayaquil",
    "horario_humano": "Lunes a Sábado de 09:00 a 18:00 (Ecuador)",
    "horario_bot": "24/7 los 365 días del año",
    "duracion_diagnostico_minutos": 30,
    "correo_contacto": "jeremycanarte70@gmail.com",
    "telefonos": {
        "principal": {
            "nombre": "Uno de nuestros agentes",
            "rol": "Atención al Cliente",
            "numero_internacional": "+593981462870",
            "numero_formato": "+593 98 146 2870",
        },
        "danilo": {
            "nombre": "Uno de nuestros agentes",
            "rol": "Atención al Cliente",
            "numero_internacional": "+593981462870",
            "numero_formato": "+593 98 146 2870",
        },
        "jeremy": {
            "nombre": "Uno de nuestros agentes",
            "rol": "Atención al Cliente",
            "numero_internacional": "+593981462870",
            "numero_formato": "+593 98 146 2870",
        },
    },
    "planes_servicios": {
        "whatsapp_ai": {
            "nombre": "Configuración WhatsApp AI",
            "precio_usd": 49,
            "tipo_pago": "pago_unico",
            "mensualidad_usd": 0,
            "plazo_dias_habiles": 5,
        },
        "bot_esencial": {
            "nombre": "Bot IA Esencial",
            "precio_usd": 79,
            "tipo_pago": "implementacion_mas_mensualidad",
            "mensualidad_base_usd": 25,
            "plazo_dias_habiles": 5,
        },
        "bot_profesional": {
            "nombre": "Bot IA Profesional con Google Calendar",
            "precio_usd": 119,
            "tipo_pago": "implementacion_mas_mensualidad",
            "mensualidad_base_usd": 50,
            "plazo_dias_habiles": 5,
        },
        "landing_page": {
            "nombre": "Landing Page Profesional",
            "precio_usd": 99,
            "tipo_pago": "pago_unico",
            "plazo_dias_habiles": 5,
        },
        "web_corporativa": {
            "nombre": "Sitio Web Corporativo Autogestionable",
            "precio_usd": 220,
            "tipo_pago": "pago_unico",
            "plazo_dias_habiles_min": 14,
            "plazo_dias_habiles_max": 21,
        },
        "ecommerce": {
            "nombre": "Tienda E-commerce con Pasarela",
            "precio_usd": 390,
            "tipo_pago": "pago_unico",
            "plazo_dias_habiles_min": 14,
            "plazo_dias_habiles_max": 21,
        },
        "combo_todo_en_uno": {
            "nombre": "Combo Todo-en-Uno (Landing $99 + Bot Esencial $79)",
            "precio_usd": 149,
            "ahorro_usd": 29,
        },
    },
    "garantia_soporte_dias": 30,
}
