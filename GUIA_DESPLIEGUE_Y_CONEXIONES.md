# Despliegue de DISAFY en Cloudflare Pages

## Sitio web estático

El frontend se publica en Cloudflare Pages. El backend FastAPI no se ejecuta en Pages: permanece como un servicio separado y la ruta `/api/*` se reenvía al endpoint configurado en `_redirects`.

### Despliegue conectado a Git

En Cloudflare, crea un proyecto Pages conectado al repositorio y configura:

- **Directorio raíz:** `/`
- **Comando de compilación:** `python scripts/build_pages.py`
- **Directorio de salida:** `dist`

El script crea `dist/` con una lista explícita de archivos públicos del frontend. Así, el despliegue no incluye el código Python, pruebas ni archivos de configuración del backend.

### Subida directa

Ejecuta `python scripts/build_pages.py` en la raíz del repositorio y sube únicamente el contenido generado en `dist/`.

La URL temporal del proyecto es `https://disafy.pages.dev`. El dominio propio se puede conectar después.

## Backend y API del chat

Pages solo sirve los archivos estáticos. La API FastAPI debe seguir ejecutándose en un servidor aparte. `_redirects` reenvía `/api/*` a `https://empresapatito.duckdns.org/api/:splat`; actualiza ese destino si cambia el servidor de la API.

Configura `CORS_ORIGINS` con el origen exacto de Pages y, cuando se conecte, el dominio propio. No incluyas claves privadas en el repositorio: define las variables de entorno en el servidor del backend.

## Archivos de Pages

- `_redirects`: proxy de API y alias de páginas legales.
- `_headers`: cabeceras HTTP del sitio estático.
- `scripts/build_pages.py`: prepara la carpeta pública `dist/`.

El sitemap, `robots.txt`, CORS y las URL canónicas ya usan `disafy.pages.dev`. Se deberán actualizar al conectar el dominio propio.
