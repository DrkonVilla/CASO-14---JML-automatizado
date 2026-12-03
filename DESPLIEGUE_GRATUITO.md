# Guía de Despliegue Gratuito en la Nube (GitHub + Render + Vercel + Streamlit Cloud)

Esta guía cubre el despliegue gratuito completo de los 4 componentes requeridos en la práctica de laboratorio:

| Componente | Tecnología | Hosting Gratuito | Ruta en el Repositorio |
| :--- | :--- | :--- | :--- |
| **Código y Dataset** | Git + CSV (`N=1,470`) | **GitHub** | Raíz + `data/WA_Fn-UseC_-HR-Employee-Attrition.csv` |
| **Base de Datos** | PostgreSQL | **Render Postgres** o **Neon.tech** | Automática vía `render.yaml` |
| **Backend API + IA** | Python + FastAPI + Gemini API | **Render Web Service** | `backend/` (`render.yaml`) |
| **Frontend Web** | React + Vite + TypeScript | **Vercel** | `frontend/` (`frontend/vercel.json`) |
| **Motor ML & PoLP** | Python + Scikit-Learn + Streamlit | **Streamlit Community Cloud** | `streamlit_app/app.py` |

---

## Paso 1: Subir el código y el dataset a GitHub

Verifica que `.env` esté ignorado (ya configurado en `.gitignore`) y sube los cambios a tu repositorio:

```bash
git add .
git commit -m "feat: light/dark theme, ES/EN bilingual UI, Gemini voice chatbot, audit logs, Streamlit engine and cloud deploy configs"
git push origin main
```

Confirma en GitHub que existe el dataset público en:
- `data/WA_Fn-UseC_-HR-Employee-Attrition.csv` (SHA-256: `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`)

---

## Paso 2: Obtener API Key gratuita de Google Gemini

1. Ingresa a [Google AI Studio](https://aistudio.google.com/apikey).
2. Haz clic en **Create API key** y copia la clave generada (`AIza...`).

---

## Paso 3: Desplegar Backend (FastAPI) + PostgreSQL en Render (Gratis)

1. Crea cuenta gratuita en [render.com](https://render.com) conectada con tu GitHub.
2. Haz clic en **New + → Blueprint** y selecciona tu repositorio `CASO-14---JML-automatizado`.
3. Render detectará automáticamente `render.yaml` y creará:
   - Base de datos PostgreSQL gratuita (`jml-security-db`).
   - Servicio web FastAPI (`jml-security-backend`).
4. En las variables de entorno del servicio web, configura:
   - `GEMINI_API_KEY` = tu clave de Google AI Studio.
   - `FRONTEND_URL` = la URL de tu frontend en Vercel (la completas al terminar el Paso 4).
5. Verifica el despliegue abriendo `https://<tu-backend>.onrender.com/health` y `/docs`.

*(Alternativa para PostgreSQL sin expiración de 30 días: crear una base gratuita en [neon.tech](https://neon.tech) y pegar su `DATABASE_URL` en Render).*

---

## Paso 4: Desplegar Frontend (React + Vite) en Vercel (Gratis)

1. Ingresa a [vercel.com](https://vercel.com) con tu cuenta de GitHub.
2. Haz clic en **Add New → Project** e importa `CASO-14---JML-automatizado`.
3. Configura:
   - **Root Directory**: `frontend`
   - **Framework Preset**: `Vite`
   - **Environment Variables**:
     - `VITE_API_BASE_URL` = `https://<tu-backend>.onrender.com` (sin `/` al final)
4. Haz clic en **Deploy**.
5. Copia la URL generada por Vercel (ej. `https://caso-14-jml.vercel.app`) y pégala en `FRONTEND_URL` dentro de Render (Paso 3) para habilitar CORS.

---

## Paso 5: Desplegar el Motor Python en Streamlit Community Cloud (Gratis)

1. Ingresa a [share.streamlit.io](https://share.streamlit.io) con tu cuenta de GitHub.
2. Haz clic en **Create app → Deploy a public app from GitHub**.
3. Configura:
   - **Repository**: `DrkonVilla/CASO-14---JML-automatizado`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app/app.py`
4. Streamlit instalará automáticamente `streamlit_app/requirements.txt` y levantará el motor interactivo con el dataset `data/WA_Fn-UseC_-HR-Employee-Attrition.csv`.

---

## Verificación de Funcionalidades de la Práctica

1. **Fondo Claro / Oscuro:** Botón en el header, en el Login, o diciendo al chatbot *"Modo oscuro"* / *"Modo claro"*.
2. **Bilingüe ES / EN:** Botón `ES → EN` en el header/login, o diciendo *"Cambia a inglés"* / *"Switch to Spanish"*.
3. **Chatbot por voz y escritura (Gemini API):** Botón flotante **"Asistente Gemini Voz"** (abajo a la derecha) o módulo **Asistente IA Gemini**. Permite dictado por micrófono (Web Speech API) y respuesta hablada (TTS).
4. **Bitácora de Auditoría:** Módulo **Auditoría y Bitácora** (`AuditLogs`) registra cada comando de voz (`AI_VOICE_COMMAND`), consulta (`AI_CHAT_QUERY`), cambio de tema (`THEME_CHANGE`), cambio de idioma (`LANGUAGE_CHANGE`) y navegación entre módulos con `correlation_id`.
