# Deploy ReelSchema (Vercel + Render)

Frontend → **Vercel**  
Backend API → **Render**

---

## Before you start

1. Push this project to **GitHub**
2. Keep secrets out of git (`.env` is ignored)
3. Have your **GROQ_API_KEY** ready

---

## Step 1 — Deploy API on Render

1. Go to [https://render.com](https://render.com) and sign in with GitHub
2. Click **New +** → **Web Service**
3. Select this repository
4. Configure:

| Setting | Value |
|---------|-------|
| Name | `reelschema-api` |
| Language | Python |
| Root Directory | leave empty (repo root = `pydanticProject`) |
| Build Command | `pip install -r requirements-api.txt` |
| Start Command | `uvicorn api:app --host 0.0.0.0 --port $PORT` |

5. Add **Environment Variables**:

| Key | Value |
|-----|-------|
| `GROQ_API_KEY` | your Groq key |
| `ALLOWED_ORIGINS` | `http://localhost:5173` *(update after Vercel URL exists)* |
| `PYTHON_VERSION` | `3.11.9` |

6. Click **Create Web Service**
7. Wait for deploy, then copy your API URL, e.g.:

```text
https://reelschema-api.onrender.com
```

8. Test:

```text
https://reelschema-api.onrender.com/health
```

Should return: `{"status":"ok"}`

---

## Step 2 — Deploy frontend on Vercel

1. Go to [https://vercel.com](https://vercel.com) and sign in with GitHub
2. **Add New…** → **Project** → import this repo
3. Configure:

| Setting | Value |
|---------|-------|
| Root Directory | `frontend` |
| Framework Preset | Vite |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Install Command | `npm install` |

4. Add **Environment Variable**:

| Key | Value |
|-----|-------|
| `VITE_API_URL` | `https://reelschema-api.onrender.com` *(your Render URL, no trailing slash)* |

5. Click **Deploy**
6. Copy your site URL, e.g.:

```text
https://reelschema.vercel.app
```

---

## Step 3 — Connect CORS (important)

1. Back in **Render** → your API → **Environment**
2. Update:

| Key | Value |
|-----|-------|
| `ALLOWED_ORIGINS` | `https://reelschema.vercel.app,http://localhost:5173` |

Use your real Vercel domain.

3. **Manual Deploy** / restart the Render service

---

## Step 4 — Verify

1. Open your Vercel site
2. Click **Start**
3. Paste a movie description → **Extract movie schema**
4. JSON should appear

If extract fails:

- Check `VITE_API_URL` on Vercel (must be the Render URL)
- Check `ALLOWED_ORIGINS` on Render includes your Vercel domain
- Check Render logs for Groq / parsing errors
- Free Render services sleep when idle (first request can take ~30–60s)

---

## Local development (still works)

```powershell
# API
cd pydanticProject
.\venv\Scripts\python.exe -m uvicorn api:app --reload --host 127.0.0.1 --port 8000

# Frontend
cd frontend
npm run dev
```

Use `frontend/.env`:

```text
VITE_API_URL=http://127.0.0.1:8000
```

---

## Files added for deploy

- `frontend/vercel.json` — SPA routing on Vercel
- `frontend/.env.example` — frontend env template
- `requirements-api.txt` — slim backend deps for Render
- `render.yaml` — optional Render Blueprint
- `.env.example` — backend env template
- `api.py` — CORS reads `ALLOWED_ORIGINS`
