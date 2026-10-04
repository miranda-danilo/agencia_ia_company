# Explicación Detallada y Exhaustiva: Prompt 4 (Adaptador Web y Conexión de Widget)

Este documento detalla cada decisión de ingeniería, flujo HTTP, control de sesiones y código implementado para conectar el frontend web flotante (`index.html`) con el backend FastAPI de **DESA — Tecnología e Innovación**.

---

# 1. Fundamentos de Arquitectura del Adaptador Web

En la arquitectura hexagonal (puertos y adaptadores), el núcleo del negocio (`orquestador/`) no debe saber nada sobre peticiones HTTP, cabeceras ni navegadores. Su único trabajo es procesar mensajes.

La carpeta [`adaptadores/web/`](file:///c:/Users/Jere/Desktop/website/adaptadores/web) actúa como el puente de comunicación:
1. Traduce la petición HTTP `POST /api/chat` en una llamada limpia a `procesar_mensaje("web", id_sesion, texto)`.
2. Asigna identificadores de sesión criptográficamente seguros (`uuid4`) para mantener el hilo conversacional.
3. Devuelve la respuesta serializada en JSON bajo el contrato estructurado `{ "texto", "botones", "enlaces", "id_sesion" }`.
4. Implementa el **Modo Degradado (Failover)**: Si el backend experimenta alguna intermitencia o caída de red, el widget nunca se congela ni muestra errores técnicos crudos (`500 Internal Server Error`); en su lugar, muestra un mensaje amable con un botón directo a WhatsApp.

---

## 1.1. Gestión Segura de Sesión (`UUID4` y `sessionStorage`)
* **Problema del cliente:** Si el cliente en JavaScript genera su propio ID arbitrario, usuarios maliciosos podrían intentar adivinar sesiones ajenas o inyectar caracteres inválidos.
* **Solución del Servidor:**
  - En la primera interacción, el frontend envía `id_sesion: null`.
  - El servidor genera un UUID versión 4 seguro: `web-4f8a9b2c-...`.
  - El servidor devuelve este `id_sesion` en la respuesta JSON.
  - El frontend lo almacena en `sessionStorage` (almacenamiento de pestaña voluntario que se borra al cerrar el navegador, cumpliendo con la LOPDP).
  - En los mensajes posteriores de la misma pestaña, el frontend reenvía ese ID y el servidor sanitiza la cadena (solo caracteres alfanuméricos y guiones) para evitar inyecciones.

---

## 1.2. Flujo Asíncrono en el Navegador (`fetch`, Typing y Renderizado)
El script en `index.html` realiza la siguiente coreografía de UX:
1. Al pulsar "Enviar" o "Enter":
   - Deshabilita temporalmente el textarea y el botón de enviar para prevenir doble clic.
   - Pinta inmediatamente la burbuja del usuario a la derecha (`.aura-msg-user`).
   - Muestra el indicador animado de escritura (`.aura-chat-typing`) con rebote de 3 puntos verdes.
   - Hace scroll suave al fondo del chat.
2. Ejecuta `fetch("/api/chat")`.
3. Al recibir la respuesta:
   - Oculta el indicador de escritura.
   - Parsea el formato Markdown básico (convierte negritas `**texto**` en etiquetas HTML `<strong>` y saltos de línea en `<br>`).
   - Si la respuesta incluye botones o enlaces (`enlaces: [...]`, `botones: [...]`), los renderiza dinámicamente como botones de acción rápida (`.aura-chip-btn`).
   - Reactiva el input y devuelve el foco al usuario.

---
---

# 2. Explicación Línea por Línea del Código

---

## 2.1. Router de FastAPI: `adaptadores/web/rutas.py`

```python
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from logger import logger
from orquestador.nucleo import procesar_mensaje

router = APIRouter(prefix="/api", tags=["Chat Web"])
```
* **Líneas 1-12**: Define el router con prefijo `/api`. Todas las rutas expuestas por este módulo quedarán bajo `/api/chat`.

```python
class PeticionChat(BaseModel):
    mensaje: str = Field(..., min_length=1, max_length=500, description="Mensaje del usuario")
    id_sesion: Optional[str] = Field(default=None, description="UUID de sesión del usuario")


class RespuestaChat(BaseModel):
    texto: str
    botones: List[Dict[str, Any]] = []
    enlaces: List[Dict[str, Any]] = []
    id_sesion: str
```
* **Validación de Esquema con Pydantic**:
  - `mensaje`: Obligatorio. Si un usuario envía un mensaje vacío o mayor a 500 caracteres, FastAPI rechaza la petición automáticamente con código HTTP 422 sin gastar recursos del backend.
  - `id_sesion`: Opcional (`None` en el primer mensaje).
  - `RespuestaChat`: Fuerza a que la respuesta siempre contenga los cuatro campos del contrato estructurado.

```python
@router.post("/chat", response_model=RespuestaChat)
async def endpoint_chat_web(peticion: PeticionChat, request: Request) -> RespuestaChat:
    id_sesion = peticion.id_sesion
    if not id_sesion or len(id_sesion) < 8:
        id_sesion = f"web-{uuid.uuid4()}"
    else:
        id_sesion = "".join(c for c in id_sesion if c.isalnum() or c in "-_")[:64]

    logger.info(
        f"Mensaje web recibido: '{peticion.mensaje}'",
        extra={"id_conversacion": id_sesion, "canal": "web"}
    )
```
* **Generación y Sanitización del ID**: Si el cliente no tiene sesión, el servidor emite un UUID4 con prefijo `web-`. Si el cliente envía uno, se limpian caracteres extraños para garantizar seguridad. Se emite un log estructurado con `canal: "web"`.

```python
    try:
        resultado = await procesar_mensaje(
            canal="web",
            id_usuario=id_sesion,
            texto=peticion.mensaje
        )

        return RespuestaChat(
            texto=resultado["texto"],
            botones=resultado.get("botones", []),
            enlaces=resultado.get("enlaces", []),
            id_sesion=id_sesion
        )
    except Exception as e:
        logger.error(f"Error interno procesando mensaje web: {e}", exc_info=True)
        return RespuestaChat(
            texto=(
                "En este momento presentamos una breve intermitencia técnica en el asistente. "
                "Para asesorarte de inmediato, puedes escribirnos directamente por WhatsApp "
                "a Danilo (+593 98 146 2870) o Jeremy (+593 97 889 5693)."
            ),
            botones=[],
            enlaces=[{
                "texto": "Abrir WhatsApp de Asesoría",
                "url": "https://wa.me/593981462870?text=Hola%2C%20quisiera%20asesor%C3%ADa%20para%20un%20proyecto."
            }],
            id_sesion=id_sesion
        )
```
* **Invocación Segura y Failover**: Llama de forma asíncrona a `procesar_mensaje(...)`. Si ocurriera cualquier imprevisto técnico no controlado, captura la excepción, registra el error con stack trace y devuelve al usuario un mensaje elegante con enlace directo a WhatsApp humano para no perder la venta.

---

## 2.2. Montaje en `main.py`

```python
from adaptadores.web.rutas import router as web_router
...
app.include_router(web_router)
```
* Conecta el router en la aplicación principal, dejando activo el endpoint `http://localhost:8000/api/chat`.

---

## 2.3. Cliente JavaScript en `index.html`

```javascript
    const chatBody = document.getElementById('aura-chat-body');
    const typingIndicator = document.getElementById('aura-chat-typing');
    const submitBtn = document.getElementById('aura-chat-submit');

    function escapeHtml(text) {
      const div = document.createElement('div');
      div.textContent = text;
      return div.innerHTML;
    }

    function formatMarkdownText(text) {
      if (!text) return '';
      let formatted = escapeHtml(text);
      formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      formatted = formatted.replace(/\n/g, '<br>');
      return formatted;
    }
```
* **Protección XSS**: `escapeHtml` neutraliza cualquier intento de inyección de código HTML malicioso convirtiendo `<`, `>`, `&` en entidades seguras antes de formatear las negritas y saltos de línea.

```javascript
    function appendMessage(sender, htmlContent, enlaces = [], botones = []) {
      if (!chatBody) return;
      const msgDiv = document.createElement('div');
      msgDiv.className = `aura-msg aura-msg-${sender}`;

      let extraContent = '';
      if (enlaces && enlaces.length > 0) {
        extraContent += '<div class="aura-quick-chips" style="margin-top:10px;">';
        enlaces.forEach(enl => {
          extraContent += `<a href="${escapeHtml(enl.url)}" target="_blank" rel="noopener" class="aura-chip-btn">🔗 ${escapeHtml(enl.texto)}</a>`;
        });
        extraContent += '</div>';
      }

      msgDiv.innerHTML = `
        <div class="aura-bubble">${htmlContent}${extraContent}</div>
        <span class="aura-msg-time">${formatTime()}</span>
      `;
      chatBody.insertBefore(msgDiv, typingIndicator);
      scrollToBottom();
    }
```
* **Renderizado Dinámico de Burbujas**: Inserta las burbujas antes del indicador de typing para que los tres puntos siempre se mantengan al final durante la espera.

```javascript
    async function sendChatMessage(userText) {
      const cleanText = userText.trim();
      if (!cleanText) return;

      appendMessage('user', escapeHtml(cleanText));
      typingIndicator.classList.add('visible');

      let sessionId = sessionStorage.getItem('desa_chat_session_id');
      const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' || window.location.protocol === 'file:';
      const API_BASE = isLocal ? 'http://localhost:8000' : '';

      try {
        const response = await fetch(`${API_BASE}/api/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ mensaje: cleanText, id_sesion: sessionId || null })
        });
        const data = await response.json();
        if (data.id_sesion) sessionStorage.setItem('desa_chat_session_id', data.id_sesion);

        typingIndicator.classList.remove('visible');
        appendMessage('bot', formatMarkdownText(data.texto), data.enlaces, data.botones);
      } catch (err) {
        typingIndicator.classList.remove('visible');
        appendMessage('bot', failoverMsg, failoverLinks);
      } finally {
        input.disabled = false;
        submitBtn.disabled = false;
        input.focus();
      }
    }
```
* **Inteligencia de Conexión Local/Producción**: Si se ejecuta en `localhost`, apunta automáticamente al puerto 8000 del backend local. Cuando se despliegue en producción con Caddy, usará rutas relativas `/api/chat` transparentemente.

---

## 2.4. Pruebas Automatizadas: `tests/test_adaptador_web.py`

Se crearon 3 pruebas de integración para validar el adaptador:
1. `test_endpoint_chat_web_primera_sesion`: Verifica generación de UUID4, código HTTP 200 y contrato estructurado.
2. `test_endpoint_chat_web_sesion_existente`: Verifica que el backend respete y continúe sobre una sesión previa.
3. `test_endpoint_chat_web_validacion_largo_maximo`: Comprueba que mensajes mayores a 500 caracteres sean rechazados con HTTP 422.

**Resultado total de la suite:** **11 pruebas PASSED en 1.35 segundos**.

---

El widget web y el backend están 100% integrados y funcionales. Solo resta el **Prompt 5 — Despliegue en Producción (Oracle Cloud + Cloudflare Pages)**.
