"""
Logger estructurado en JSON con enmascaramiento de datos personales.
"""

import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict

# Forzar codificación UTF-8 en Windows para evitar caracteres corruptos (diamond question marks)
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def enmascarar_datos_sensibles(texto: str) -> str:
    if not isinstance(texto, str):
        return texto
    patron_correo = r'([a-zA-Z0-9_.+-])[a-zA-Z0-9_.+-]*([a-zA-Z0-9_.+-])@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)'
    texto_limpio = re.sub(patron_correo, r'\1***\2@\3', texto)
    patron_telefono = r'(\+?\d{2,3})?\s*(\d{2,3})\s*(\d{3})\s*(\d{3,4})'
    texto_limpio = re.sub(patron_telefono, r'\1 \2 *** \4', texto_limpio)
    return texto_limpio


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": enmascarar_datos_sensibles(record.getMessage()),
            "module": record.module,
            "line": record.lineno,
        }
        if hasattr(record, "id_conversacion") and record.id_conversacion:
            log_entry["id_conversacion"] = record.id_conversacion
        if hasattr(record, "canal") and record.canal:
            log_entry["canal"] = record.canal
        return json.dumps(log_entry, ensure_ascii=False)


def setup_logger(name: str = "disafy_bot", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


logger = setup_logger()
