# AMMOS V1 — GitHub Upload & Live Link Deployment Guide

## 1. GitHub Upload Checklist (Kya Upload Karna Hai vs Kya Nahi Karna)

### Upload Karne Wali Files & Folders (Safe for GitHub):
- Root config & deploy files:
  - `.gitignore`
  - `.dockerignore`
  - `.env.example`
  - `Dockerfile`
  - `docker-compose.yml`
  - `render.yaml`
  - `requirements.txt`
  - `alembic.ini`
  - `README.md`
  - `.github/workflows/ci.yml`
- Backend, Agents, Prompts, Database & Tests:
  - `backend/`
  - `agents/`
  - `prompts/`
  - `database/`
  - `scripts/`
  - `tests/`
  - `docs/`
  - `deployment/docker-compose.prod.yml`
  - `deployment/nginx.conf`
  - `deployment/production.env.example`
  - `deployment/deployment.sh`
  - `deployment/deployment.ps1`
- Frontend (`frontend/`):
  - `frontend/app/`
  - `frontend/components/`
  - `frontend/context/`
  - `frontend/services/`
  - `frontend/styles/`
  - `frontend/utils/`
  - `frontend/Dockerfile`
  - `frontend/vercel.json`
  - `frontend/.env.example`
  - `frontend/package.json`
  - `frontend/package-lock.json`
  - `frontend/next.config.js`
  - `frontend/tailwind.config.js`
  - `frontend/postcss.config.js`
  - `frontend/tsconfig.json`
  - `frontend/next-env.d.ts`

### GitHub Par Upload NAHI Karna Hai (Already `.gitignore`d / Sensitive):
- `.env` & `deployment/.env.production` (secrets / passwords / tokens)
- `storage/identity_store.json` & `storage/storage_data/` (user hashes & generated ZIPs)
- `.venv/`, `frontend/node_modules/`, `frontend/.next/`, `__pycache__/`, `*.db`, `*.zip`

---

## 2. GitHub Push Commands (One-Time Safe Cleanup + Push)

Kyunki pehle ke git index mein `storage/identity_store.json` aur test `.zip` tracked the, push karne se pehle unhe sirf git index se remove karein (local disk par file safe rahegi):

```powershell
cd "D:\YDB\Projects\YBD 1Business"

# 1. Remove sensitive local runtime files from Git tracking (keeps files on disk)
git rm --cached -f storage/identity_store.json
git rm --cached -r -f storage/storage_data/

# 2. Verify status cleanly (.env and storage/identity_store.json must NOT be tracked)
git status -s

# 3. Commit & Push to your GitHub repository
git add .
git commit -m "AMMOS V1 production deployment & cloud readiness"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git push -u origin main
```

---

## 3. Live Link Generate Karne Ke 2 Sabse Easy Tareeke

### Option A: Render Blueprint (Ek Saath Backend + Frontend + PostgreSQL + Redis Live Link)
1. GitHub par repo push karne ke baad https://dashboard.render.com/blueprints open karein.
2. **New Blueprint Instance** click karke apna GitHub repo select karein (`render.yaml` auto-detect ho jayega).
3. Deploy ke waqt / baad environment variables set karein:
   - `ammos-backend` par:
     - `ALLOWED_ORIGINS` = `https://<your-frontend-name>.onrender.com`
     - `OLLAMA_HOST` = agar remote/tunneled Ollama chalana ho (optional; na hone par offline fallback cleanly handle hota hai)
   - `ammos-frontend` par:
     - `NEXT_PUBLIC_BACKEND_URL` = `https://<your-backend-name>.onrender.com`
     - `NEXT_PUBLIC_WS_URL` = `wss://<your-backend-name>.onrender.com`
4. Deploy finish hote hi aapko live HTTPS URL mil jayega (first visit par `/setup` se apna CEO account create karein).

### Option B: Vercel (Frontend Live Link) + Render / Railway (Backend Live Link)
1. **Backend:** Render par Web Service (Docker, `Dockerfile`) + PostgreSQL deploy karein (`DATABASE_URL`, `SECRET_KEY`, `ENVIRONMENT=production`, `ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app` set karein).
2. **Frontend (Vercel):** https://vercel.com/new par GitHub repo import karein, **Root Directory** = `frontend` select karein, aur Environment Variables add karein:
   - `NEXT_PUBLIC_BACKEND_URL` = `https://<your-backend-url>`
   - `NEXT_PUBLIC_WS_URL` = `wss://<your-backend-url>`
3. Deploy click karte hi `https://<your-app>.vercel.app` live link ready ho jayegi.
