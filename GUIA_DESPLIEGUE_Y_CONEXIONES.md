# 🚀 Guía Maestra de Despliegue y Conexión — DISAFY Tecnología e Innovación

Esta guía detalla paso a paso cómo subir tu web sin marcas de agua, conectar tu bot de IA a la nube, vincular WhatsApp Business (Meta) y Google Calendar para agendamiento real.

---

## 1. Dónde y Cómo Subir la Web Gratis (Sin Marca de Agua)

Netlify añade el banner *"Powered by Netlify"* en su plan gratuito. Las dos mejores alternativas 100% gratuitas, profesionales y **sin ninguna marca de agua** son:

### Opción A: Cloudflare Pages (Recomendada ⭐)
- **Ventajas:** Ancho de banda ilimitado, CDN global hiperrápida, SSL automático gratis y **cero marcas de agua**.
- **Pasos para desplegar en 2 minutos:**
  1. Ve a [dash.cloudflare.com](https://dash.cloudflare.com/) y crea tu cuenta gratuita.
  2. En el menú lateral izquierdo, haz clic en **Workers y Pages** > **Crear aplicación** > Pestaña **Pages**.
  3. Tienes dos métodos:
     - **Vía Git (Automático):** Conecta tu repositorio de GitHub y configura un directorio de salida que contenga únicamente los archivos estáticos del frontend. No uses la raíz del repositorio como salida: también contiene el código y la configuración del backend.
     - **Subida Directa (Sin Git):** Elige **Cargar recursos directos** (*Upload assets*) y sube únicamente los archivos públicos del frontend (`index.html`, páginas legales, `assets/`, iconos, `_headers` y `_redirects`). No subas el repositorio completo.
  4. ¡Listo! Tendrás una URL inmediata `https://disafy-web.pages.dev` y puedes conectarle tu propio dominio (ej. `disafy.ec`) con SSL gratis en 1 clic.

### Opción B: Vercel
- **Ventajas:** Excelente rendimiento y despliegues instantáneos desde GitHub o CLI.
- **Pasos:**
  1. Entra a [vercel.com](https://vercel.com/) y regístrate con tu cuenta de GitHub.
  2. Haz clic en **Add New...** > **Project**.
  3. Importa el repositorio de DISAFY. En *Framework Preset*, déjalo en **Other**.
  4. Haz clic en **Deploy**. Tendrás tu web en `https://tu-proyecto.vercel.app` sin ninguna marca de agua.

---

## 2. Cómo Poner en Marcha el Backend en tu Servidor Oracle Cloud (`disafy-bot`)

Configura un servidor propio y guarda su dirección, usuario SSH y ubicación de la llave privada únicamente en tu gestor de secretos o equipo local, no en este repositorio público.

### A. Datos de Conexión del Servidor
- **IP o nombre del servidor:** configúralo en el entorno local, no en el repositorio.
- **Usuario SSH y ruta de la llave privada:** consérvalos de forma privada.
- **Dominio / SSL:** `https://<TU_DOMINIO_API>`
- **Endpoint del Chat Web:** `https://<TU_DOMINIO_API>/api/chat`
- **Endpoint Webhook WhatsApp:** `https://<TU_DOMINIO_API>/api/whatsapp/webhook`

---

### B. Comando Exacto para Conectarte por SSH
Abre una terminal y sustituye los valores de ejemplo por los datos de tu servidor:

```bash
ssh -i "<RUTA_LOCAL_DE_TU_LLAVE_PRIVADA>" <USUARIO_SSH>@<IP_O_HOST_DEL_SERVIDOR>
```

---

### C. Cómo Actualizar el Bot en tu Servidor con los Nuevos Cambios

Una vez conectado dentro de tu servidor Oracle:

1. **Entra a la carpeta del bot:**
   ```bash
   cd ~/disafy-bot
   ```

2. **Si sincronizas vía Git:**
   ```bash
   git pull origin main
   ```

   *(Alternativa sin Git: sustituye los valores y ejecuta el comando desde otra terminal local.)*
   ```bash
   scp -i "<RUTA_LOCAL_DE_TU_LLAVE_PRIVADA>" -r <CARPETA_LOCAL_DEL_PROYECTO> <USUARIO_SSH>@<IP_O_HOST_DEL_SERVIDOR>:~/disafy-bot/
   ```

3. **Reiniciar el servicio para que tome el nuevo flujo inteligente:**
   - **Si usas Docker Compose (Recomendado):**
     ```bash
     docker compose down
     docker compose up -d --build
     ```
   - **Si lo tienes corriendo como servicio de Systemd:**
     ```bash
     sudo systemctl restart disafy-bot
     ```
   - **O si lo corres directo con uvicorn:**
     ```bash
     # Detén el proceso anterior y corre:
     uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
     ```

4. **Verificar el estado del bot:**
   ```bash
   curl http://localhost:8000/health
   ```
   O desde tu navegador en cualquier lugar:
   ```
   https://<TU_DOMINIO_API>/health
   ```
   *(Responderá `{"status":"ok", ...}` confirmando que está 100% operativo).*

---

## 3. Inteligencia Artificial Gratuita (Google Gemini API)

Para que el bot no use solo las reglas programadas sino IA generativa avanzada que entienda cualquier consulta con lenguaje natural:

1. Entra a [Google AI Studio](https://aistudio.google.com/).
2. Inicia sesión con tu cuenta de Google y haz clic en **Get API Key** > **Create API Key**.
3. Es **100% gratuita** con límites muy amplios para pymes (Gemini 1.5 Flash).
4. Pega tu clave en `disafy-bot/.env`:
   ```env
   LLM_PROVIDER=gemini
   LLM_MODEL=gemini-2.5-flash
   GEMINI_EMBEDDING_MODEL=gemini-embedding-001
   GEMINI_API_KEY=<TU_CLAVE_PRIVADA_DE_GEMINI>
   ```
5. Reinicia el servidor. Ahora tu bot responderá con comprensión conversacional profunda.

Configura `CORS_ORIGINS` con los dominios exactos de tu web, separados por comas; no uses `*`. El endpoint `/api/chat` limita a 20 solicitudes por minuto y por IP dentro de cada proceso de la API.

---

## 4. Conexión con WhatsApp Business y Facebook (Meta Cloud API)

Tu bot ya cuenta con el adaptador listo en `channels/whatsapp_adapter.py`.

### Pasos en Meta for Developers:
1. Entra a [developers.facebook.com](https://developers.facebook.com/) y crea una cuenta de desarrollador.
2. Haz clic en **Mis Apps** > **Crear App** > Tipo: **Otro** > Selecciona **Negocios**.
3. En el panel de productos de la app, busca **WhatsApp** y haz clic en **Configurar**.
4. Meta te asignará:
   - Un número de prueba temporal.
   - Un **Identificador de número de teléfono** (`Phone Number ID`).
   - Un **Token temporal** (luego puedes generar uno permanente en *Usuarios del sistema*).
5. Coloca estos datos en tu `disafy-bot/.env`:
   ```env
   WHATSAPP_PHONE_NUMBER_ID=<ID_DE_TU_NUMERO>
   WHATSAPP_TOKEN=<TOKEN_PRIVADO_DE_META>
   WHATSAPP_VERIFY_TOKEN=<TOKEN_ALEATORIO_CONFIGURADO_POR_TI>
   ```
6. **Configurar el Webhook en Meta:**
   - En el menú lateral de WhatsApp en Meta, ve a **Configuración** > **Webhook**.
   - Haz clic en **Editar**:
     - **URL de devolución de llamada:** `https://tu-backend.com/api/whatsapp/webhook`
     - **Identificador de verificación:** `disafy_secret_token_2026`
   - Haz clic en **Verificar y Guardar**.
   - En los campos de suscripción del webhook, marca la casilla **messages**.
7. ¡Listo! Cualquier mensaje que llegue a ese número de WhatsApp será respondido automáticamente por tu bot con la misma inteligencia, catálogo y agendamiento que en la web.

---

## 5. Google Calendar para Agendamiento en Vivo

El bot ya verifica disponibilidad y calcula alternativas. Para conectarlo a tu calendario real:

1. Ve a [Google Cloud Console](https://console.cloud.google.com/).
2. Crea un proyecto y habilita **Google Calendar API**.
3. En **Credenciales**, crea un *ID de cliente de OAuth 2.0* (Tipo: *App de escritorio*).
4. Descarga el archivo JSON, renómbralo a `credentials.json` y colócalo en la carpeta `disafy-bot/`.
5. La primera vez que el bot agende, se abrirá una ventana en tu navegador para que autorices con tu cuenta de Google. Se creará automáticamente un archivo `token.json`.
6. A partir de ese momento, cada cita confirmada por un cliente se insertará en tiempo real en tu Google Calendar y le enviará el enlace de Google Meet.

---

## 6. Resumen de Archivos Listos para Desplegar

- **Frontend:** Sube los archivos de la raíz (`index.html`, etc.) a **Cloudflare Pages**.
- **Backend:** Sube la carpeta `disafy-bot/` a tu servidor en la nube (Render, Railway o VPS) con sus dependencias en `requirements.txt`.
- **IA:** Clave gratuita de **Google AI Studio** en `.env`.
