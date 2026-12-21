# CivicPilot
Guides Tamil Nadu users through five public services. It never submits applications.

Run (Windows): double-click `start.bat` (needs Python 3.10-3.12 and Node 20).
Manual: `cd backend && pip install -r requirements.txt && uvicorn main:app --port 8000`, then `cd frontend && npm install && npm run dev`.

App http://localhost:5173, API docs http://127.0.0.1:8000/docs
Tests: `cd backend && python tests/smoke.py` (server running; creates and deletes its own test data).
Demo mode needs no key. Optional keys in `.env` only reword the final message.
Data is curated by hand and may be out of date: verify on the official sites.

## Deploy
Backend (Render): New > Blueprint > this repo (uses `render.yaml`).
Frontend (Vercel): root `frontend`, preset Vite, build `npm run build`, output `dist`, env `VITE_API_URL=https://<your-service>.onrender.com`.
Free Render storage is temporary, and there are no logins: all visitors share the same cases and documents.
