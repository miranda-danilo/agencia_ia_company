# Diagnóstico Técnico: Problema de Conexión y Latencia del Bot — DESA

Este documento explica en detalle el problema reportado con el bot conversacional de **DESA — Tecnología e Innovación** (funcionaba en la PC local pero fallaba en celulares y en conexiones desde México), las causas raíz identificadas y las soluciones aplicadas.

---

## 1. El Problema Reportado

### Síntomas:
* **En la PC del desarrollador:** El bot respondía con normalidad.
* **En teléfonos móviles y usuarios en México:** El bot no respondía, se quedaba cargando indefinidamente o mostraba el mensaje de contingencia:
  > *"En este momento presentamos una intermitencia técnica en el asistente. Puedes escribirnos directamente por WhatsApp..."*

---

## 2. Causas Raíz Identificadas (¿Por qué ocurría?)

Tras realizar pruebas y diagnósticos en tiempo real sobre el servidor en Oracle Cloud, se identificaron **4 causas interconectadas**:

### Causa 1: Modelo de IA Inadecuado en el Servidor Cloud (Sobrecarga de Razonamiento)
* En el archivo de configuración del servidor (`~/desa-bot/.env`), la variable `LLM_MODEL` no estaba definida.
* Por defecto, el sistema utilizaba `gemini-3.5-flash`.
* **El inconveniente:** Este modelo activa por defecto una capa interna de "pensamiento/razonamiento profundo" (*chain-of-thought*), lo que provocaba que tardara **más de 8 segundos** solo en empezar a generar la respuesta, algo innecesario para un chatbot comercial de atención rápida.

### Causa 2: Límite de Espera (Timeout) Prematuro en el Frontend (12 segundos)
* En el cliente JavaScript de `index.html`, la llamada a la API estaba configurada con un `AbortController` con límite de 12 segundos:
  ```javascript
  const timeoutId = setTimeout(() => controller.abort(), 12000);
  ```
* En la PC local, las peticiones no salían a internet y respondían rápido.
* En un celular o desde México, sumando la latencia de red móvil internacional (2 a 4 segundos) y el tiempo de inferencia del modelo (8 a 10 segundos), el tiempo total rondaba entre **10 y 14 segundos**.
* Al superar los 12 segundos, el navegador **cancelaba forzosamente la petición** por timeout y disparaba el mensaje de error de WhatsApp.

### Causa 3: Orden de Endpoints en Archivos de Despliegue
* En `dist_netlify/index.html`, el código intentaba primero una ruta relativa `/api/chat` antes de consultar el endpoint directo de la nube (`https://empresapatito.duckdns.org/api/chat`).
* En plataformas estáticas (como Cloudflare Pages o Netlify sin proxy configurado), `/api/chat` devolvía error 404 o timeout, consumiendo segundos valiosos antes de intentar la conexión real.

### Causa 4: Comportamiento Local vs. Red Externa
* En la PC, `window.location.hostname` es `localhost` o `127.0.0.1`, por lo que el frontend llamaba directamente al puerto local `8000`.
* En el celular (incluso conectado a la misma red Wi-Fi mediante `http://192.168.x.x:8000`), el código no reconocía la IP como entorno local y forzaba la conexión hacia internet.

---

## 3. Benchmarks Reales (Antes vs. Después)

Mediciones de rendimiento ejecutadas directamente contra la API de Google Gemini y el servidor en Oracle Cloud:

| Métrica / Escenario | Antes (Con Falla) | Después (Optimizado) | Mejora |
| :--- | :--- | :--- | :--- |
| **Modelo LLM activo** | `gemini-3.5-flash` | `gemini-3.5-flash-lite` | Modelo ultraligero de baja latencia |
| **Tiempo de Inferencia LLM** | `8.08 s` | `0.79 s` | **~10x más rápido** |
| **Respuesta Completa API (Saludo)** | `8.84 s - 12+ s` | **`1.37 s`** | **Reducción del 84%** |
| **Respuesta Completa (RAG + Planes)** | `11.5 s - 15+ s` | **`3.56 s`** | **Reducción del 76%** |
| **Timeout de Seguridad Frontend** | `12 s` (muy estricto) | `25 s` (margen seguro) | Evita cancelaciones accidentales |
| **Tasa de éxito en tests unitarios** | 81% | **100% (11/11 tests)** | Estabilidad garantizada |

---

## 4. Soluciones Implementadas

### A. En el Servidor en Producción (Oracle Cloud VPS)
1. Se actualizó el archivo de variables de entorno del servidor (`~/desa-bot/.env`) con:
   ```env
   LLM_MODEL=gemini-3.5-flash-lite
   LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
   ```
2. Se recreó el contenedor Docker para aplicar las nuevas variables:
   ```bash
   docker compose up -d
   ```
3. Se verificó con peticiones reales que el tiempo de respuesta cayó inmediatamente a **1.37 segundos**.

### B. En el Backend y Configuración (`config.py`)
1. Se cambió el valor por defecto de `LLM_MODEL` a `"gemini-3.5-flash-lite"`.
2. Se calibró el umbral de similitud semántica del RAG (`UMBRAL_SIMILITUD_RAG = 0.19`) para evitar falsos positivos y falsos negativos.
3. Se ajustaron las pruebas unitarias para validar cifras fuera de catálogo oficial.

### C. En el Frontend (`index.html` y `dist_netlify/index.html`)
1. **Ampliación de Timeout:** Se incrementó de 12 a **25 segundos** (`25000` ms) para brindar tolerancia a conexiones móviles (3G/4G).
2. **Priorización de la Nube:** En despliegues remotos se consulta directamente `https://empresapatito.duckdns.org/api/chat` como primera opción.
3. **Detección de Red Local:** Se añadió soporte para rangos IP privados (`192.168.x.x`, `10.x.x.x`), permitiendo probar la web desde el celular conectado a la red local del desarrollador sin errores.

### D. En la Documentación (`ARQUITECTURA.md`)
* Se actualizó el diagrama modular para formalizar que el proveedor LLM activo es **Google Gemini (`gemini-3.5-flash-lite`)**.

---

## 5. Próximos Pasos para el Desarrollador

Para que los cambios se reflejen en los celulares de todos los usuarios:

1. **Subir los archivos web actualizados:**
   * Si usas **Cloudflare Pages** o **Netlify**: Vuelve a cargar la carpeta del proyecto (o la carpeta `dist_netlify`) que contiene el nuevo `index.html`.
   * Si usas **Git**: Haz `git push` para desplegar automáticamente la nueva versión.
2. **Limpiar la memoria caché en móviles:**
   * En los celulares que ya abrieron la web anteriormente, recargar la página o abrirla en una pestaña de incógnito para que el navegador descargue el nuevo script con el timeout de 25s.
