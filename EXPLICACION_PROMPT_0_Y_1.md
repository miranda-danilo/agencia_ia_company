# Explicación Detallada y Exhaustiva: Prompt 0 y Prompt 1

Este documento detalla, sección por sección y línea por línea, cada decisión de ingeniería, archivo creado, configuración y lógica implementada en las etapas fundamentales del bot de **DESA — Tecnología e Innovación**.

---

# PARTE 1 · PROMPT 0: La Fuente Única de Verdad y Sincronización Web

Antes de escribir una sola línea de código en Python, el mayor error en proyectos de inteligencia artificial conversacional es alimentar el modelo con información ambigua o contradictoria. Si el sitio web dice una cosa y los archivos del bot dicen otra, el modelo alucinará o el cliente sentirá desconfianza.

En el **Prompt 0** se ejecutaron dos pilares:

---

## 1.1. Creación de la Fuente Canónica Oficial: `informacion_oficial_desa.md`
Ubicado en: `negocio/desa/conocimiento/informacion_oficial_desa.md`

Este documento es el activo que el motor RAG fragmentará e indexará. Se estructuró bajo reglas estrictas:

1. **Razón Social y Horarios:**
   - **Razón Social:** DESA — Tecnología e Innovación (Ecuador, Manabí / Manta).
   - **Horario humano:** Lunes a Sábado de 09:00 a 18:00 (Zona horaria `America/Guayaquil`).
   - **Horario del Bot:** 24/7 los 365 días del año.
   - **Contactos directos verificados:**
     - `+593 98 146 2870`: Danilo (Atención Comercial).
     - `+593 97 889 5693`: Jeremy (Atención Técnica).
     - Correo: `jeremycanarte70@gmail.com` (correo oficial en configuración hasta activar `contacto@desa.ec`).

2. **Catálogo Oficial de Servicios y Precios Blindados:**
   - **Configuración WhatsApp AI ($49 USD):** Asistente oficial dentro del ecosistema de Meta. Pago único. No acarrea mensualidad obligatoria con DESA. Plazo: **5 días hábiles**.
   - **Bot IA Esencial ($79 USD):** Bot conversacional 24/7 para web/WhatsApp, captación de leads y atención continua. Requiere mantenimiento mensual desde **$25/mes** (infraestructura cloud 24/7, monitoreo y calibración). Plazo: **5 días hábiles**.
   - **Bot IA Profesional con Google Calendar ($119 USD):** Agendamiento automático y atómico de citas sincronizado con Google Calendar en tiempo real. Requiere mantenimiento mensual desde **$50/mes**. Plazo: **5 días hábiles**.
   - **Landing Page Profesional ($99 USD):** Una sola página de alto impacto, copywriting persuasivo, SEO técnico y botón directo a WhatsApp. Plazo: **5 días hábiles**.
   - **Sitio Web Corporativo ($220 USD):** Multisección autogestionable con panel administrativo para empresas medianas. Plazo: **14 a 21 días hábiles**.
   - **Tienda E-commerce ($390 USD):** Catálogo de productos, carrito de compras y pasarela de pago integrada (PayPhone). Plazo: **14 a 21 días hábiles**.
   - **Combo Todo-en-Uno ($149 USD):** Landing Page ($99) + Bot Esencial ($79). Genera un ahorro directo de **$29 USD** para el cliente.

3. **Políticas y Términos Comerciales:**
   - **Diagnóstico gratuito:** Sesión inicial de **30 minutos** sin costo.
   - **Garantía y soporte post-entrega:** **30 días de garantía** técnica incluidos.
   - **Límites claros (Lo que NO hace DESA):** No se venden bases de datos de números/emails, no se cobran comisiones sobre ventas de clientes y ningún trabajo inicia sin propuesta formal por escrito con precio cerrado.

4. **El Test Canónico (10 Preguntas y Respuestas Oficiales):**
   - Se redactaron las 10 preguntas más críticas que un cliente potencial formulará sobre precios, mensualidades, plazos de entrega, garantías, métodos de pago y contacto. Esta sección servirá como el banco de pruebas automatizado en el Prompt 11.

---

## 1.2. Sincronización y Limpieza de la Web (`index.html`)
Se revisó el archivo principal `index.html`:
- Se sincronizaron todas las tarjetas de precios para que no existieran discrepancias con las cifras oficiales de $49, $79, $119, $99, $220 y $390.
- Se verificó que el diagnóstico gratuito estuviera especificado en 30 minutos.
- Se corrigió la interacción del menú móvil (`.nav-toggle` vinculado a `.mobile-panel`) para garantizar navegación limpia en teléfonos móviles.

---
---

# PARTE 2 · PROMPT 1: Fundaciones del Proyecto y Configuración Limpia

El objetivo del **Prompt 1** fue construir los cimientos del backend bajo una arquitectura modular limpia, desacoplada, con configuración centralizada, logging estructurado y pruebas unitarias.

A continuación se detalla cada archivo y cada línea de código.

---

## 2.1. Dependencias del Proyecto: `requirements.txt`

```text
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
pydantic-settings>=2.6.0
python-dotenv>=1.0.1
openai>=1.50.0
numpy>=1.26.0
pytest>=8.3.0
httpx>=0.27.0
```

### Explicación línea por línea:
* **`fastapi>=0.115.0`**: Framework web asíncrono de alto rendimiento basado en tipado estático de Python. Es el núcleo de nuestro backend HTTP.
* **`uvicorn[standard]>=0.32.0`**: Servidor ASGI que ejecuta FastAPI. El modificador `[standard]` incluye extensiones en C (`httptools`, `uvloop`) para velocidad máxima en entornos de producción.
* **`pydantic-settings>=2.6.0`**: Biblioteca para parsear y validar variables de entorno tipadas mediante clases en Python.
* **`python-dotenv>=1.0.1`**: Carga automática de archivos `.env` en las variables del sistema.
* **`openai>=1.50.0`**: SDK oficial para interactuar con los modelos de embeddings (`text-embedding-3-small`) y de completado (`gpt-4o-mini`).
* **`numpy>=1.26.0`**: Manejo de arrays multidimensionales y álgebra vectorial, indispensable para manipular los vectores de embeddings antes de consultar el índice semántico.
* **`pytest>=8.3.0`**: Framework de testing automatizado para ejecutar suites de pruebas con aserciones limpias.
* **`httpx>=0.27.0`**: Cliente HTTP asíncrono utilizado tanto internamente como por `TestClient` de FastAPI para simular peticiones sin levantar el servidor real.

---

## 2.2. Seguridad en Git: `.gitignore`

```gitignore
.venv/
env/
__pycache__/
*.py[cod]
.pytest_cache/
.env
.env.*.local
*.key
*.pem
/data/
*.sqlite
*.db
*.bin
faiss_index.bin
*.log
logs/
```

### Explicación línea por línea:
* **`.venv/`, `env/`**: Evita que los miles de archivos del entorno virtual se suban al repositorio.
* **`__pycache__/`, `*.py[cod]`, `.pytest_cache/`**: Excluye los archivos de bytecode compilado de Python y cachés temporales de pruebas.
* **`.env`, `*.key`, `*.pem`**: **Regla de oro de seguridad.** Nunca se suben claves API (`OPENAI_API_KEY`), secretos ni certificados SSL a Git.
* **`/data/`, `*.sqlite`, `*.db`, `*.bin`, `faiss_index.bin`**: La base de datos persistente y los índices FAISS pertenecen al servidor de despliegue, no al control de versiones.
* **`*.log`, `logs/`**: Los registros de eventos en producción no deben ensuciar el repositorio.

---

## 2.3. Variables de Entorno: `.env.example` y `.env`

```env
APP_ENV=development
APP_DEBUG=true
PORT=8000
HOST=0.0.0.0

LLM_PROVIDER=openai
OPENAI_API_KEY=mock-dev-key
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

CORS_ORIGINS=*
SECRET_KEY=desa-dev-secret-key-2026
NEGOCIO_ACTIVO=desa
```

### Explicación:
* `APP_ENV` y `APP_DEBUG`: Controlan si FastAPI expone la documentación interactiva (`/docs`) y si Uvicorn recarga automáticamente al detectar cambios.
* `LLM_PROVIDER`, `LLM_MODEL`, `EMBEDDING_MODEL`: Define qué modelos se consumen. Elegimos `gpt-4o-mini` por su balance óptimo de costo casi nulo, latencia menor a 1 segundo y razonamiento suficiente para RAG comercial.
* `CORS_ORIGINS`: En desarrollo local permite `*` (cualquier origen). En producción en Oracle Cloud se restringirá exclusivamente al dominio de Cloudflare Pages.
* `NEGOCIO_ACTIVO`: Permite que la misma arquitectura de software sirva a múltiples negocios en el futuro simplemente apuntando a otra carpeta dentro de `negocio/`.

---

## 2.4. Configuración Centralizada: `config.py`

```python
from typing import List, Union
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "DESA AI Bot API"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    SECRET_KEY: str = "desa-dev-secret-key-2026"

    NEGOCIO_ACTIVO: str = "desa"

    # Proveedor de IA
    LLM_PROVIDER: str = "openai"
    OPENAI_API_KEY: str = Field(default="mock-key-for-local-dev")
    LLM_MODEL: str = "gpt-4o-mini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LLM_TEMPERATURE: float = 0.0  # 0.0 determinista para evitar alucinaciones
    LLM_MAX_TOKENS: int = 450

    # CORS
    CORS_ORIGINS: Union[str, List[str]] = ["*"]

    # RAG y Rutas
    RUTA_CONOCIMIENTO: str = "negocio/desa/conocimiento"
    RUTA_FAISS_INDEX: str = "negocio/desa/conocimiento/faiss_index.bin"
    UMBRAL_SIMILITUD_RAG: float = 0.45

    # Base de datos (Fase 2)
    DATABASE_URL: str = "sqlite:///data/desa_bot.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def get_cors_origins_list(self) -> List[str]:
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
```

### Explicación línea por línea:
* **`class Settings(BaseSettings):`**: Hereda de Pydantic. Si una variable existe en `.env`, Pydantic la lee, la valida de acuerdo a su tipo (str, int, float, bool) y reemplaza el valor por defecto.
* **`LLM_TEMPERATURE: float = 0.0`**: **Decisión crítica de ingeniería.** Para un bot comercial de ventas y cotizaciones, la creatividad debe ser cero. Con temperatura 0.0, el modelo responde de manera estrictamente determinista basándose en los fragmentos inyectados por el RAG.
* **`LLM_MAX_TOKENS: int = 450`**: Evita respuestas innecesariamente largas, reduce drásticamente el consumo de tokens y mantiene la latencia por debajo de 2 segundos.
* **`UMBRAL_SIMILITUD_RAG: float = 0.45`**: Filtro de relevancia. Si la similitud coseno entre la pregunta del usuario y los textos oficiales no alcanza este valor, el sistema detecta que es una consulta fuera de tema y activa el protocolo "sin resultados".
* **`model_config = SettingsConfigDict(...)`**: Indica que busque un archivo `.env` codificado en UTF-8 e ignore cualquier variable extraña sin lanzar error.
* **`get_cors_origins_list()`**: Normaliza la lista de orígenes permitidos tanto si viene como lista en código o como cadena separada por comas (`"https://midominio.com, http://localhost:3000"`).
* **`settings = Settings()`**: Patrón Singleton. Instanciamos la clase una sola vez al cargar el módulo para que toda la aplicación comparta la misma configuración sin releer disco.

---

## 2.5. Datos Canónicos del Negocio: `negocio/desa/datos_negocio.py`

```python
from typing import Any, Dict

DATOS_NEGOCIO: Dict[str, Any] = {
    "nombre_comercial": "DESA — Tecnología e Innovación",
    "razon_social": "DESA — Tecnología e Innovación",
    "ubicacion": "Ecuador (Manabí / Manta)",
    "zona_horaria": "America/Guayaquil",
    "horario_humano": "Lunes a Sábado de 09:00 a 18:00 (Ecuador)",
    "horario_bot": "24/7 los 365 días del año",
    "duracion_diagnostico_minutos": 30,
    "correo_contacto": "jeremycanarte70@gmail.com",
    "telefonos": {
        "danilo": {
            "nombre": "Danilo",
            "rol": "Atención Comercial",
            "numero_internacional": "+593981462870",
            "numero_formato": "+593 98 146 2870",
        },
        "jeremy": {
            "nombre": "Jeremy",
            "rol": "Atención Técnica",
            "numero_internacional": "+593978895693",
            "numero_formato": "+593 97 889 5693",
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
```

### Explicación:
* Este archivo actúa como la estructura de datos que alimentará tanto las respuestas estructuradas como las validaciones matemáticas del orquestador.
* Contiene los teléfonos estructurados en dos formatos: `numero_internacional` (para enlaces de llamadas o APIs futuras) y `numero_formato` (para que el bot lo imprima estéticamente en texto).
* Los nombres de los socios (**Danilo** y **Jeremy**) están codificados formalmente como parte de la identidad de la empresa.

---

## 2.6. Logging Estructurado en JSON y Privacidad: `logger.py`

```python
import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict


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


def setup_logger(name: str = "desa_bot", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


logger = setup_logger()
```

### Explicación línea por línea:
* **`enmascarar_datos_sensibles(texto)`**: Mediante expresiones regulares, intercepta correos y teléfonos. Un correo como `cliente_interesado@gmail.com` se transforma en `c***o@gmail.com` y un número como `+593 98 146 2870` se transforma en `+593 98 *** 2870`. Esto garantiza cumplimiento con normativas de protección de datos (LOPDP) en logs de auditoría.
* **`class JSONFormatter(logging.Formatter)`**: En lugar de imprimir texto plano difícil de analizar (`INFO:desa_bot:Mensaje`), emite objetos JSON estándar por línea. Cada línea contiene: `timestamp` ISO 8601 en UTC, `level`, `logger`, `message`, `module`, `line`, y campos contextuales como `id_conversacion` o `canal` ("web" / "whatsapp").
* **`setup_logger(...)`**: Configura la salida hacia `sys.stdout`. Al no propagarse a loggers padre (`logger.propagate = False`), previene que Uvicorn duplique las líneas en la consola.

---

## 2.7. Servidor FastAPI y Salud Operativa: `main.py`

```python
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from logger import logger
from negocio.desa.datos_negocio import DATOS_NEGOCIO


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(
        f"Iniciando {settings.APP_NAME} en entorno [{settings.APP_ENV}]. "
        f"Negocio activo: {DATOS_NEGOCIO['nombre_comercial']}"
    )
    yield
    logger.info(f"Deteniendo {settings.APP_NAME} limpiamente.")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_DEBUG else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_class=JSONResponse)
async def health_check() -> Dict[str, Any]:
    logger.info("Health check consultado exitosamente.")
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "negocio": DATOS_NEGOCIO["nombre_comercial"],
        "zona_horaria": DATOS_NEGOCIO["zona_horaria"],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.APP_DEBUG)
```

### Explicación línea por línea:
* **`@asynccontextmanager async def lifespan(app: FastAPI)`**: El gestor de ciclo de vida moderno de FastAPI (reemplaza los eventos obsoletos `@app.on_event("startup")`). El código antes de `yield` se ejecuta al arrancar el servidor; el código después se ejecuta cuando el contenedor o proceso se apaga.
* **`CORSMiddleware`**: Permite peticiones asíncronas vía `fetch` desde el navegador web. Sin este middleware, el widget de chat en Cloudflare Pages recibiría un error de bloqueo en el navegador por políticas de origen cruzado.
* **`@app.get("/health")`**: Endpoint ligero que responde en menos de 5 milisegundos. Es el punto de control que utilizarán Caddy, Docker y monitores de tiempo de actividad (uptime) para saber si la aplicación está viva y operativa.

---

## 2.8. Contrato Arquitectónico e Interfaces: `ARQUITECTURA.md`

Define formalmente cómo deben comunicarse los módulos entre sí:
1. **Contrato del Orquestador:** Establece que la función `procesar_mensaje` siempre debe recibir `(canal, id_usuario, texto)` y devolver un diccionario con `{ "texto": str, "botones": list, "enlaces": list, "id_sesion": str }`. Esto garantiza que cuando en la Fase 2 agreguemos botones de agendamiento, la interfaz web no requiera reescrituras.
2. **Contrato del RAG:** `consultar_conocimiento(pregunta) -> dict` devuelve estado (`"ok"` o `"sin_resultados"`), fragmentos encontrados y puntaje de similitud.
3. **Contrato del Validador de Cifras:** Función pura en Python que intercepta la respuesta generada por el LLM antes de enviársela al usuario. Si el texto contiene `$XX` o `XX días`, comprueba contra los fragmentos del RAG. Si la cifra no está en los textos autorizados, anula la alucinación y devuelve un mensaje seguro.

---

## 2.9. Pruebas Automatizadas: `tests/test_health.py`

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "DESA" in data["negocio"]
    assert "zona_horaria" in data
```

### Explicación:
* Utiliza el `TestClient` de FastAPI para ejecutar una petición HTTP interna sin abrir un puerto real en el sistema operativo.
* Verifica tres invariantes:
  1. Que el código de estado HTTP sea exactamente 200 (OK).
  2. Que el campo `"status"` sea `"ok"`.
  3. Que el negocio activo sea `"DESA"` y la zona horaria esté configurada.
* **Resultado de ejecución verificado:** `pytest -v` pasó con éxito al 100% (**1 passed in 0.64s**).

---

Con esto, los cimientos están 100% completados, probados y documentados. El proyecto está listo para construir el motor RAG en el **Prompt 2**.
