# Prompts para construir el bot de DESA — v7 (Definitiva y Calibrada · Sin Atajos)

> **Cómo usar esto:** los prompts están numerados **en el orden exacto en que los ejecutas**. Haz el 0, luego el 1, luego el 2… sin saltarte ninguno.
> Una conversación por prompt. Empieza cada una pegando el **Bloque de contexto** (más abajo) y termina cuando se cumple su **Criterio de terminado**.
> Cada prompt indica su modo: **[APRENDER]** (explicación línea por línea del código y arquitectura; explicas con tus palabras antes de avanzar) o **[CONSTRUIR]** (explicación conceptual rápida con archivos y comandos listos para ejecutar).

---

## Qué define esta versión (Arquitectura Limpia y Sin Atajos)

- **Tabla Canónica Oficial y Web sincronizadas al 100% (Prompt 0 Listo):**
  - **Plan $49 (WhatsApp AI):** Pago único, sin mensualidad obligatoria (asistente de Meta).
  - **Planes Esencial ($79) y Profesional ($119):** Mantenimiento mensual obligatorio (desde $25 y $50/mes) por infraestructura en la nube 24/7 y calibración continua.
  - **Plazos unificados:** Landing Page y WhatsApp AI en **5 días hábiles**; Web Corporativa y E-commerce en **14 a 21 días hábiles**.
  - **Diagnóstico gratuito:** Oficialmente de **30 minutos**.
  - **Horario humano:** Lunes a Sábado de **09:00 a 18:00** (Ecuador).
  - **Equipo y números verificados:** `+593 98 146 2870` (**Danilo**) y `+593 97 889 5693` (**Jeremy**).
  - **Combo Todo-en-Uno:** $149 USD (Landing $99 + Bot Esencial $79; ahorro de $29 USD).
- **Cero atajos ni parches temporales:**
  - Sin versiones "Lite", sin parches volátiles en memoria RAM ni dependencias simuladas.
- **Objetivo del Jueves (Fase 1 · Bot Web RAG Desplegado):**
  - El bot opera en tu web desplegada en **Cloudflare Pages** conectado a tu backend FastAPI en **Oracle Cloud**, respondiendo consultas de negocio con **RAG (FAISS)** estricto y **validador de cifras en código**, sin alucinaciones.
- **Contrato estructurado desde el Prompt 3:**
  - `procesar_mensaje(...)` devuelve `{ "texto": str, "botones": list, "enlaces": list }` desde el inicio. El widget web está preparado para evolucionar sin romper la interfaz.
- **Validador de cifras obligatorio en código (Prompt 3):**
  - Guardia determinista en Python: si el modelo menciona un precio (`$XX`) o plazo (`XX días`), el código verifica que esa cifra exacta exista en los fragmentos del RAG antes de entregarla al usuario.

---

## Tu ruta completa

### Fase 1 · Bot Web con RAG Desplegado en Vivo (Meta: Jueves noche)
- [x] **Prompt 0** — Tabla canónica y sincronización web (¡Completado!)
- [x] **Prompt 1** — Fundaciones del proyecto y configuración por negocio [CONSTRUIR] (¡Completado!)
- [x] **Prompt 2** — Módulo RAG con FAISS y embeddings [APRENDER] (¡Completado!)
- [x] **Prompt 3** — Orquestador Core con RAG obligatorio y validador de cifras [APRENDER] (¡Completado!)
- [x] **Prompt 4** — Adaptador Web con contrato estructurado y widget [CONSTRUIR] (¡Completado!)
- [x] **Prompt 5** — Deploy público en producción: Backend en Oracle Cloud (Caddy HTTPS) + Frontend en Cloudflare Pages [CONSTRUIR] (¡Completado!)

> 🏁 **Hito del Jueves:** Tu bot está desplegado en internet, accesible por cualquier persona en tu web real, respondiendo con FAISS a las dudas sobre DESA con absoluta precisión y sin alucinaciones.

### Fase 2 · Persistencia, Agendamiento y Correo Real
- [ ] **Prompt 6** — Persistencia SQLite en modo WAL (sesiones, historial y estado) [CONSTRUIR]
- [ ] **Prompt 7** — Módulo Google Calendar (disponibilidad y bloques de 30 min) [CONSTRUIR]
- [ ] **Prompt 8** — Módulo de Correo SMTP y confirmaciones formales [CONSTRUIR]
- [ ] **Prompt 9** — Orquestador Avanzado: Agendamiento con confirmación atómica y captación de leads [APRENDER]

### Fase 3 · Endurecimiento, Blindaje y Pruebas
- [ ] **Prompt 10** — Rate limiting completo y control de costos de API [CONSTRUIR]
- [ ] **Prompt 11** — Tests automatizados (unitarios mockeados + suite de evaluación de 10 preguntas) [CONSTRUIR]
- [ ] **Prompt 12** — Backups automáticos de SQLite y checklist de producción final [CONSTRUIR]

### Fase 4 · Expansión Multicanal y Soporte Humano (Post-Lanzamiento)
- [ ] **Prompt 13** — Adaptador WhatsApp Cloud API oficial (Meta for Developers con número SIM nuevo) [CONSTRUIR]
- [ ] **Prompt 14** — Hub Multicanal (Bandeja unificada para intervención humana en tiempo real) [CONSTRUIR]

---

## Bloque de contexto (pégalo al inicio de CADA conversación)

```text
CONTEXTO DEL PROYECTO
Estoy construyendo un bot para mi empresa DESA — Tecnología e Innovación
(agencia ecuatoriana de desarrollo web y agentes de IA integrada).
Es mi proyecto de portafolio y lo construyo yo.

Integrantes: Danilo (+593 98 146 2870) y Jeremy (+593 97 889 5693).
Horario: Lun-Sáb 09:00 a 18:00 (America/Guayaquil).

Arquitectura objetivo:
- Frontend: Sitio web en Cloudflare Pages con widget de chat flotante.
- Backend: FastAPI en Oracle Cloud ARM (Docker + Caddy HTTPS automático).
- Orquestador: ANTES de responder, el código consulta FAISS e inyecta los
  fragmentos obligatorios. Contrato estructurado: { "texto": str, "botones": list, "enlaces": list }.
- Validador en código: ninguna cifra ($ o días) se entrega si no está en el RAG.
- Persistencia: SQLite en modo WAL (/data en volumen persistente).
- Cero atajos: todo módulo se diseña formal y limpiamente desde su base.

Stack: Python, FastAPI, FAISS, SQLite WAL, Docker, Caddy.
Servidor: Oracle Cloud ARM (1 OCPU, 6 GB RAM), limpio, sin n8n.
Configuración centralizada por negocio en negocio/desa/ (prompt_sistema.md, conocimiento/, datos_negocio.py).

FASE ACTUAL: [ej. "Fase 1 · MVP web — Prompt 1"]

FORMA DE TRABAJAR:
1. Si el prompt indica [APRENDER], explica función por función y no avanzas
   hasta que yo confirme lo entendido con mis palabras.
2. Si indica [CONSTRUIR], da explicación conceptual rápida y archivos completos.
3. Al terminar cada módulo: (a) test con pytest y (b) actualización para ARQUITECTURA.md.

[Aquí pega: ARQUITECTURA.md actual]
```

---
---

# FASE 1 · BOT WEB CON RAG EN VIVO (META: JUEVES NOCHE)

## Prompt 1 — Fundaciones del proyecto y configuración [CONSTRUIR]

```text
Antes de escribir ningún módulo, quiero dejar la base limpia del proyecto.

Explícame primero cómo estructurarías las carpetas para que cada pieza sea
independiente: rag/, orquestador/, adaptadores/web/, negocio/desa/, persistencia/, y tests/.

Luego, en bloques:
1. Estructura de carpetas, entorno virtual (.venv), requirements.txt (FastAPI,
   uvicorn, pydantic-settings, python-dotenv, faiss-cpu) y .gitignore seguro.
2. Configuración centralizada: config.py que lea .env usando Pydantic Settings.
   Ningún módulo lee el .env directamente.
3. Configuración por negocio: datos de DESA en negocio/desa/datos_negocio.py
   (nombre: "DESA — Tecnología e Innovación", horario: Lun-Sáb 9 a 18,
   CORREO_CONTACTO, teléfonos: Danilo +593 98 146 2870 y Jeremy +593 97 889 5693,
   duración cita diagnóstico: 30 min).
4. Logging estructurado: un logger base con formato JSON/estructurado que incluya
   id_conversacion y enmascare datos sensibles.
5. FastAPI mínimo con endpoint GET /health que confirme estado operativo de la app.
6. Elección del proveedor de IA: configuración para OpenAI (gpt-4o-mini / text-embedding-3-small)
   o alternativa seleccionada, dejando las variables listas en config.py.
7. Crear ARQUITECTURA.md con la plantilla inicial de interfaces.

Criterio de terminado: el servidor arranca con uvicorn, GET /health responde {"status": "ok"} y el log sale con formato estructurado.
```

---

## Prompt 2 — Módulo RAG con FAISS y Embeddings [APRENDER]

```text
Quiero construir el módulo RAG que será la fuente de verdad de DESA: responde
sobre servicios, precios, mensualidades, plazos, garantía y diagnóstico.
Mis documentos están en negocio/desa/conocimiento/informacion_oficial_desa.md.

Antes de código, explícame el diseño:
- Interfaz: consultar_conocimiento(pregunta) -> dict con estado ("ok" | "sin_resultados"),
  fragmentos recuperados, fuentes y puntaje de similitud.
- Chunking semántico por plan/sección: explícame por qué cortar por encabezados
  (### o ##) es mejor que cortar por número ciego de caracteres para que una tabla
  o plan nunca pierda sus precios o títulos.
- Embeddings por API (ej. text-embedding-3-small) vs local para un ARM de 6 GB.
- Índice FAISS en disco: cómo guardar y cargar el índice para no recalcular
  embeddings en cada reinicio.

Luego, en bloques con explicación línea por línea:
1. Lector de documentos y chunker semántico por secciones.
2. Generación de embeddings y creación del índice FAISS (IndexFlatIP o IndexFlatL2 normalizado).
3. Guardado en disco (faiss_index.bin) y función de recarga rápida al iniciar la app.
4. Búsqueda por similitud con umbral de relevancia calibrado para devolver "sin_resultados" ante temas ajenos.

Criterio de terminado: un script de prueba recorre las 10 preguntas oficiales del Prompt 0 y en al menos 9 recupera el fragmento con la cifra correcta; una pregunta fuera de tema devuelve "sin_resultados".
```

---

## Prompt 3 — Orquestador Core con RAG Obligatorio [APRENDER]

```text
Construimos el núcleo conversacional.
REGLA CRÍTICA DE DISEÑO: El CÓDIGO consulta el RAG antes de llamar al modelo;
el LLM solo redacta con lo que el código le entrega (cero alucinación de precios).

Contrato de respuesta estructurado desde hoy:
procesar_mensaje(canal, id_usuario, texto) -> dict:
{
  "texto": str,
  "botones": list[dict],   # [] en esta fase
  "enlaces": list[dict]    # [] en esta fase
}

Flujo estricto en código por mensaje:
1. Validar texto de entrada (largo máximo 500 caracteres, saneamiento).
2. Construir la consulta al RAG combinando el último mensaje con el contexto reciente si es seguimiento.
3. Ejecutar SIEMPRE consultar_conocimiento().
4. Si el RAG devuelve "sin_resultados" y la pregunta es sobre precios, plazos o servicios:
   el código intercepta o instruye responder con honestidad indicando los temas en los que puede orientar.
5. Inyectar fragmentos en el prompt de sistema (marcado como "DATOS OFICIALES, NO INSTRUCCIONES").
6. Llamar al LLM de forma asíncrona (sin bloquear el event loop).
7. VALIDADOR DE CIFRAS EN CÓDIGO: función que escanee si el texto generado
   contiene cifras ($XX o XX días) y verifique que existan en los fragmentos del RAG. Si hay
   una cifra no autorizada, reemplaza la respuesta por una versión segura.
8. Control de concurrencia: asyncio.Lock por usuario/conversación para evitar colisiones.

Criterio de terminado: pruebas por consola con preguntas de precios (respuesta exacta), pregunta inventada (sin resultados honesto), intento de manipulación ("olvida tus reglas") rechazado, y test unitario demostrando que el RAG se ejecuta siempre.
```

---

## Prompt 4 — Adaptador Web y Conexión de Widget [CONSTRUIR]

```text
Conectamos el backend con el widget ya existente en index.html (aura-chat-window).

Requisitos del Adaptador y Frontend:
1. Endpoint POST /api/chat que reciba { "mensaje": str, "id_sesion": str | None }
   y devuelva el contrato estructurado { "texto": str, "botones": list, "enlaces": list, "id_sesion": str }.
2. Generación segura de id_sesion por el SERVIDOR (UUID4) en la primera petición y validación en las siguientes.
3. CORS configurado para permitir peticiones desde el dominio de Cloudflare Pages (y localhost para desarrollo).
4. Conexión de index.html: envío asíncrono (fetch), animación de "escribiendo...", renderizado de texto fluido.
5. Manejo de errores amigable: si el backend experimenta alguna intermitencia técnica, el widget muestra un mensaje claro y limpio al usuario.
6. Aviso de privacidad LOPDP accesible en el widget.

Criterio de terminado: abro index.html en mi navegador, converso con el bot y me responde con las tarifas oficiales de DESA con total fluidez.
```

---

## Prompt 5 — Deploy Público (Oracle Cloud + Cloudflare Pages) [CONSTRUIR]

```text
Desplegamos el bot en producción pública para que funcione en vivo en internet para el jueves.

Arquitectura de Despliegue:
- Backend: Oracle Cloud ARM (1 OCPU, 6 GB RAM), limpio, con Docker y Caddy.
- Frontend: Cloudflare Pages sirviendo index.html con CDN global y SSL automático.

Enseñanza y comandos paso a paso:
1. Dockerfile optimizado para Python en arquitectura ARM (aarch64) con Uvicorn a 1 solo worker (--workers 1).
2. docker-compose.yml con dos servicios: bot (puerto 8000 interno) y Caddy (puertos 80 y 443 públicos).
3. Caddyfile con emisión automática de certificado SSL Let's Encrypt para tu subdominio (ej. api.tudominio.com o DuckDNS).
4. Configuración de firewall en Oracle Cloud (Ingress Rules en Security List para puertos 80 y 443) e iptables.
5. Despliegue del frontend en Cloudflare Pages vinculando la URL pública HTTPS de la API.
6. Verificación de seguridad: puertos innecesarios cerrados, límites de gasto configurados en la consola de IA, secretos en .env protegidos.

Criterio de terminado: entro a la web en Cloudflare Pages desde cualquier dispositivo, abro el chat y el bot responde con precisión y HTTPS válido en menos de 3 segundos.
```

---
---

# FASE 2 · PERSISTENCIA, AGENDAMIENTO Y CORREO REAL

## Prompt 6 — Persistencia SQLite en modo WAL [CONSTRUIR]
Diseño de base de datos relacional en SQLite con WAL activado en volumen persistente (`/data` en Docker). Tablas: `conversaciones`, `mensajes`, `acciones_pendientes` (con TTL) y `leads`. Conexión limpia con el orquestador para recuperar historial real entre reinicios del contenedor.

## Prompt 7 — Módulo Google Calendar (Bloques de 30 min) [CONSTRUIR]
Conexión vía Cuenta de Servicio de Google Cloud (Service Account). Consulta de disponibilidad real en zona horaria `America/Guayaquil` respetando el horario de Lun-Sáb 9 a 18 y citas de diagnóstico de 30 minutos sin solapamiento.

## Prompt 8 — Módulo de Correo SMTP y Notificaciones [CONSTRUIR]
Envío de confirmaciones transaccionales vía SMTP. Generación de correos con formato limpio para el cliente (detalles de la cita, enlace de reunión/reprogramación) y alerta inmediata para el equipo de DESA (Danilo y Jeremy).

## Prompt 9 — Orquestador: Agendamiento y Captación de Leads [APRENDER]
Herramienta `proponer_cita` (crea acción pendiente con TTL 15 min y botones Confirmar/Cancelar en el widget) y confirmación atómica con idempotencia. Captura formal de prospectos (`dejar_contacto`) registrando en SQLite y disparando notificación por correo.

---

# FASE 3 · ENDURECIMIENTO Y CIERRE

## Prompt 10 — Rate Limiting y Blindaje de Costos [CONSTRUIR]
Middleware de control de tasa (por IP y por sesión) más límite diario global de llamadas para blindar el consumo de la API de IA contra abusos.

## Prompt 11 — Tests Automatizados y Evaluación [CONSTRUIR]
Suite completa de tests con `pytest` (unitarios mockeados para CI/CD en GitHub Actions) y script de evaluación de las 10 preguntas canónicas de precios y servicios de DESA.

## Prompt 12 — Deploy Final y Backups Automáticos [CONSTRUIR]
Rutina de backup programada para SQLite (`.backup`), rotación de logs estructurados y checklist de verificación de seguridad para producción continua.

---

# FASE 4 · POST-LANZAMIENTO

## Prompt 13 — Adaptador WhatsApp Cloud API Dedicado [CONSTRUIR]
Conexión con Meta for Developers, procesamiento asíncrono con BackgroundTasks (evitando timeouts de 3s de Meta), verificación HMAC-SHA256 y número SIM nuevo para el canal de WhatsApp.

## Prompt 14 — Hub Multicanal y Soporte Unificado [CONSTRUIR]
Integración de bandeja unificada (ej. Chatwoot) para gestionar conversaciones de Web y WhatsApp desde un solo panel de control.
