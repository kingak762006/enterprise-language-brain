# Enterprise Language Brain (ELB)
> Context-Aware Multilingual Semantic Intelligence for Enterprise
> Made by Atharva Koranne, SY BTech IT, PESMCOE Pune

---

## What is ELB?

ELB is a full-stack AI system that interprets ambiguous enterprise language using a **Dynamic Enterprise Semantic Layer**. It handles Hindi, English, and Hinglish queries, resolves ambiguity using department context, and learns from usage patterns.

**Key differentiator:** "Show apple performance" means different things in IT (Apple Inc. devices), Finance (AAPL stock), or Sales (Apple as a customer). ELB figures it out from context.

---

## Quick Start (Recommended)

### Prerequisites
- Docker Desktop (with at least 4 GB RAM allocated for Ollama)

### 1. Start everything

```bash
docker compose up -d
```

This starts:
- **PostgreSQL** — primary database
- **Redis** — session cache
- **Ollama** — free local LLM (downloads `llama3.2:3b` on first run, ~2 GB)
- **Backend** — FastAPI + seeds the database automatically
- **Frontend** — React SPA served via Nginx

> First start takes 3–5 minutes for Ollama to download the model.

### 2. Open the app

```
http://localhost:3000
```

Login: `admin` / `Admin@1234`

---

## LLM Options (Free)

### Option 1: Ollama (default — fully local, no API key needed)
```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2:3b
```
Model runs in Docker, no internet needed after first download.

### Option 2: Groq (free tier — fastest responses)
1. Get a free key at https://console.groq.com
2. Edit `.env`:
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_your_key_here
```
3. `docker compose up -d --build`

### Option 3: Any OpenAI-compatible API
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.together.xyz/v1   # Together.ai, OpenRouter, etc.
OPENAI_MODEL=meta-llama/Llama-3-8b-chat-hf
```

---

## Local Dev (without Docker)

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Start Postgres + Redis
docker run -d -p 5432:5432 -e POSTGRES_USER=elb_user -e POSTGRES_PASSWORD=elb_pass -e POSTGRES_DB=elb_db postgres:16-alpine
docker run -d -p 6379:6379 redis:7-alpine

# Configure .env (copy from root .env)
cp ../.env .env
# Edit DATABASE_URL, REDIS_URL, LLM settings

python seed.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev    # http://localhost:3000
```

---

## Pre-loaded Data

### Departments
| Code | Name |
|------|------|
| IT | Information Technology |
| FIN | Finance & Accounts |
| HR | Human Resources |
| SALES | Sales & CRM |

### Global Vocabulary (13 terms)
ERP, CRM, MIS, TAT, PO, SLA, KPI, GRN, BOM, EOD, SPOC, L1, L2

---

## API Reference

Full docs at `http://localhost:8000/docs`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/login` | POST | Get JWT token |
| `/api/v1/auth/register` | POST | Create account |
| `/api/v1/query/session` | POST | Create chat session |
| `/api/v1/query` | POST | Process a query |
| `/api/v1/query/clarify` | POST | Submit clarification |
| `/api/v1/admin/departments` | GET/POST | Manage departments |
| `/api/v1/admin/vocabulary` | GET/POST/DELETE | Manage vocabulary |
| `/api/v1/admin/patterns` | GET | View learned patterns |
| `/api/v1/analytics/overview` | GET | Full metrics |
| `/api/v1/analytics/queries/recent` | GET | Recent query log |
| `ws://.../api/v1/ws/chat/{session_id}` | WS | Real-time chat |

---

## Try These Queries

```
Show apple performance           → Disambiguates: fruit / Apple Inc. / stock?
Line band hai, check karo        → Hinglish: network or production line?
Issue report bhejo HR ko         → Mixed: HR gets "employee grievance" context
Server down hai abhi             → Urgency + IT context = system outage
Order release kab hoga?          → Sales = customer order, FIN = purchase order
Performance review kab hogi?     → HR = appraisal, IT = system metrics
SLA breach hua kya?              → Matches global vocab "SLA"
L2 escalate karo                 → Matches global vocab "L2 support"
```

---

## Architecture

```
React (Vite + Tailwind + Zustand)
         ↓ REST / WebSocket
FastAPI (Python 3.11)
  ├── MultilingualProcessor   — Hindi/English/Hinglish detection
  ├── AmbiguityEngine         — 20+ built-in terms, confidence scoring
  ├── DESL                    — Core orchestration pipeline
  └── LLMClient               — Ollama / Groq / OpenAI-compatible
         ↓
PostgreSQL · Redis · Ollama (local LLM)
```

---

## Credentials

| User | Password | Role |
|------|----------|------|
| admin | Admin@1234 | Admin (full access) |
| demo  | Demo@1234  | Employee |
