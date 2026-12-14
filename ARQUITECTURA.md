# Documento de Arquitectura y Contratos de Interfaces — DISAFY

Este documento define la identidad, estructura modular, interfaces entre componentes y los contratos de datos de **DISAFY**.

---

## SECCIÓN 01: ARQUITECTURA E IDENTIDAD DE MARCA

### 1.1. ADN y Significado de la Marca
* **Nombre:** DISAFY
* **Desglose del Acrónimo:**
  - **D:** Desarrollo Web
  - **I:** Inteligencia Artificial
  - **S:** Software
  - **A:** Automatizaciones
  - **-FY:** Sufijo de acción y transformación digital (estándar SaaS internacional).
* **Concepto Visual:** Transformación digital, aceleración, inteligencia y código estructurado.

### 1.2. Dominio y Canales Oficiales
* **Dominio temporal:** `disafy.pages.dev` (Cloudflare Pages).
* **Dominio propio:** `disafy.com` (pendiente de configurar).
* **Redes Sociales:** `@disafy.ec` (cercanía y presencia comercial local en Ecuador).
* **Correo Oficial:** `contacto@disafy.com`

---

## 2. Diagrama Modular de Alto Nivel

```mermaid
graph TD
    Client[Cliente: Web Widget / WhatsApp] --> Adapter[Adaptador de Entrada: Web / WhatsApp]
    Adapter --> Orchestrator[Orquestador Core]
    Orchestrator --> RAG[Módulo RAG: FAISS + Embeddings]
    Orchestrator --> LLM[Proveedor LLM: Google Gemini gemini-3.5-flash-lite]
    Orchestrator --> Validator[Validador Determinista de Cifras]
    Orchestrator --> Persistence[(Persistencia: SQLite WAL)]
    Orchestrator --> Calendar[Módulo Google Calendar - Fase 2]
    Orchestrator --> Mail[Módulo SMTP Correo - Fase 2]
```

---

## 3. Estructura de Directorios

```text
disafy/
├── .env.example              # Plantilla documentada de variables de entorno
├── .env                      # Variables de entorno locales (ignorado por Git)
├── .gitignore                # Reglas de exclusión de Git
├── config.py                 # Configuración centralizada vía Pydantic Settings
├── logger.py                 # Logging estructurado JSON con enmascaramiento
├── main.py                   # Aplicación FastAPI y endpoint /health
├── requirements.txt          # Dependencias de Python del proyecto
├── ARQUITECTURA.md           # Contratos e interfaces del sistema
│
├── adaptadores/              # Capa de entrada/salida por canal
│   └── web/                  # Adaptador para el widget web flotante
│
├── negocio/                  # Configuración específica por negocio
│   └── disafy/
│       ├── datos_negocio.py  # Datos canónicos (horarios, teléfonos, tarifas e identidad DISAFY)
│       └── conocimiento/     # Markdown con la verdad oficial para el RAG
│           └── informacion_oficial_disafy.md
│
├── orquestador/              # Lógica central del flujo conversacional
├── persistencia/             # Base de datos SQLite en modo WAL (Fase 2)
├── rag/                      # Indexación y búsqueda semántica con FAISS
└── tests/                    # Pruebas automatizadas unitarias y de integración
```

---

## 4. Contratos de Interfaces

### 4.1. Contrato del Orquestador (`procesar_mensaje`)
```python
async def procesar_mensaje(
    canal: str,           # "web" | "whatsapp"
    id_usuario: str,      # UUID de sesión o número de teléfono
    texto: str            # Mensaje enviado por el usuario
) -> dict:
    """
    Retorna un diccionario con estructura estándar:
    {
        "texto": str,
        "botones": list[dict],
        "enlaces": list[dict],
        "id_sesion": str
    }
    """
    pass
```

### 4.2. Contrato del RAG (`consultar_conocimiento`)
```python
def consultar_conocimiento(
    pregunta: str,
    top_k: int = 3
) -> dict:
    """
    Retorna:
    {
        "estado": "ok" | "sin_resultados",
        "fragmentos": list[str],
        "puntaje_similitud": float,
        "fuentes": list[str]
    }
    """
    pass
```

### 4.3. Contrato del Validador de Cifras
```python
def validar_cifras_en_respuesta(
    texto_respuesta: str,
    fragmentos_rag: list[str]
) -> tuple[bool, str]:
    """
    Verifica que cada precio ($XX) o plazo (XX días) mencionado por el LLM
    exista textualmente en los fragmentos devueltos por el RAG.
    Retorna (es_valido, texto_final_seguro).
    """
    pass
```
