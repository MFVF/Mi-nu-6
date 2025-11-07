# mi Nu — Deploy en Streamlit Cloud

Este repo está listo para publicar **mi Nu** en `streamlit.app` y usarla en iPhone como “web app” (añadir a pantalla de inicio).

## 1) Subir a GitHub
1. Crea un repositorio nuevo en GitHub (público o privado).
2. Sube **todo** el contenido de esta carpeta (incluye `app.py`, `.streamlit/config.toml`, `requirements.txt`, `parsers/`, `data/`).
3. Asegúrate de que `requirements.txt` quede en la raíz.

## 2) Publicar en Streamlit Cloud
1. Ve a https://share.streamlit.io/ (o https://streamlit.io/cloud)
2. Inicia sesión con tu cuenta de Google/GitHub.
3. **New app** → Selecciona el repo/branch → `app.py` como “Main file path”.
4. Pulsa **Deploy**. En ~2–5 min tendrás un URL del tipo:
   - `https://<tu-repo>-<tu-usuario>.streamlit.app`
5. Opcional: en **Settings → Advanced** define **Always rerun** y **theme**.

## 3) iPhone (iOS) — Agregar a pantalla de inicio (PWA-like)
> Importante: iOS solo permite “Añadir a pantalla de inicio” desde **Safari**.
1. Abre el enlace de Streamlit en **Safari**.
2. Pulsa el ícono **Compartir** → **Añadir a pantalla de inicio**.
3. Nómbrala **mi Nu** → **Añadir**. Aparecerá el ícono (logo en `data/mi_nu_logo.png`).

> En **Chrome** para iOS puedes usar la app vía web, pero **no** crear el atajo tipo app.

## 4) Personalización
- Logo: reemplaza `data/mi_nu_logo.png` (recomendado 512×512, PNG con transparencia).
- Colores: ajusta `.streamlit/config.toml` (`primaryColor`, `backgroundColor`, etc.).
- Reglas de categorías: edita `data/categorization_rules.csv` o dentro de la app según evolucione.

## 5) Dominio personalizado (opcional)
- Apunta un dominio (p.ej. `mi-nu.mx`) como **CNAME** al subdominio de `streamlit.app`.
- Configura el CNAME en tu proveedor de dominio (GoDaddy, Cloudflare, etc.).
- No es obligatorio; `streamlit.app` funciona bien tal cual.

## 6) Notas técnicas
- Python y dependencias se infieren de `requirements.txt`.
- Subidas de PDF: Streamlit permite múltiples files en `st.file_uploader`.
- Si algún PDF no parsea, verifica que sea el **estado de cuenta mensual Nu** (no “facturas” ni extractos parciales).

---
### Soporte rápido
- ¿Pantalla en blanco en iOS? Asegúrate de usar una versión reciente de Streamlit (está fijada en `requirements.txt`) y recarga.
- ¿Quisieras un build nativo para App Store? Requiere cuenta Apple Developer y empaquetado (wrapper) con WebView/React Native/Flutter.

Hecho para: **Martín Vizcarra**
