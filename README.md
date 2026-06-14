# 🤖 MarketBot — Autonomous AI Marketing Automation Agent

> **Zero-touch SEO content pipeline**: keyword research → AI analysis → content brief generation → campaign reporting — all automated via N8N orchestration and powered by Claude AI.

---

## ✨ Features

- **🔍 AI Keyword Research** — Fetches trending keywords via PyTrends + SerpAPI, analyzes with Claude AI for intent, difficulty, and recommendations
- **📝 SEO Content Briefs** — Generates structured, actionable SEO content briefs with outlines, meta descriptions, CTAs, and competitive angles
- **📊 Campaign Reports** — Automated weekly health reports with metrics, AI-generated summaries, Slack + email delivery
- **🎛️ React Dashboard** — Real-time monitoring of keywords, briefs, and reports with dark mode and responsive design
- **⚡ N8N Automation** — Complete workflow runs every Monday at 9 AM — zero manual intervention
- **🐳 Docker Ready** — Full stack spins up with a single `docker-compose up --build` command

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                         N8N Scheduler                                │
│                    (Monday 9:00 AM trigger)                          │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (:8000)                           │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐              │
│  │  Keyword     │  │  Brief       │  │  Reporter     │              │
│  │  Agent       │  │  Agent       │  │  Agent        │              │
│  │             │  │              │  │               │              │
│  │ PyTrends    │  │ Claude AI    │  │ Metrics +     │              │
│  │ SerpAPI     │  │ SEO Brief    │  │ Claude Summary│              │
│  │ Claude AI   │  │ Generator    │  │ Slack + Email │              │
│  └──────┬──────┘  └──────┬───────┘  └───────┬───────┘              │
│         │                │                  │                       │
│         └────────────────┼──────────────────┘                       │
│                          │                                          │
│                    ┌─────▼─────┐                                    │
│                    │ PostgreSQL │                                    │
│                    │  Database  │                                    │
│                    └───────────┘                                    │
└──────────────────────────────────────────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
       ┌──────────┐   ┌──────────┐   ┌──────────┐
       │  React   │   │  Celery  │   │  Redis   │
       │ Dashboard│   │  Worker  │   │  Cache   │
       │  (:3000) │   │          │   │  (:6379) │
       └──────────┘   └──────────┘   └──────────┘
```

---

## 📋 Prerequisites

- **Docker** & **Docker Compose** (v2.0+)
- **API Keys** (get these before setup):
  - [Anthropic API Key](https://console.anthropic.com/) — for Claude AI
  - [SerpAPI Key](https://serpapi.com/) — for Google search results
  - [SendGrid API Key](https://sendgrid.com/) (optional) — for email reports
  - [Slack Webhook URL](https://api.slack.com/messaging/webhooks) (optional) — for Slack notifications

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/marketbot.git
cd marketbot
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
SERPAPI_KEY=your-serpapi-key
SENDGRID_API_KEY=SG.your-sendgrid-key  # Optional
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...  # Optional
JWT_SECRET_KEY=generate-a-random-32-char-secret
```

### 3. Launch the entire stack

```bash
docker-compose up --build
```

That's it! All 7 services will start up:

| Service         | URL                          | Description              |
|-----------------|------------------------------|--------------------------|
| Backend API     | http://localhost:8000        | FastAPI REST API         |
| API Docs        | http://localhost:8000/docs   | Swagger UI               |
| Frontend        | http://localhost:3000        | React Dashboard          |
| N8N             | http://localhost:5678        | Workflow Automation      |
| Celery Flower   | http://localhost:5555        | Task Queue Monitor       |
| PostgreSQL      | localhost:5432               | Database                 |
| Redis           | localhost:6379               | Cache + Message Broker   |

---

## 🧪 Manual Agent Triggers (curl)

### Get an auth token

```bash
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/token?username=admin&password=marketbot" | jq -r '.data.access_token')
```

### Trigger keyword research

```bash
curl -X POST http://localhost:8000/api/v1/keywords/research \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"topic": "digital marketing", "limit": 20}'
```

### List recommended keywords

```bash
curl -X GET "http://localhost:8000/api/v1/keywords/?recommended=true&limit=5" \
  -H "Authorization: Bearer $TOKEN"
```

### Generate an SEO brief

```bash
curl -X POST http://localhost:8000/api/v1/briefs/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"keyword_id": "KEYWORD_UUID_HERE", "target_audience": "small business owners"}'
```

### Generate a campaign report

```bash
curl -X POST http://localhost:8000/api/v1/reports/generate \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🔄 N8N Workflow Setup

1. Open N8N at http://localhost:5678
2. Login with credentials: `admin` / `marketbot123`
3. Go to **Workflows** → **Import from File**
4. Select `n8n/marketbot_workflow.json`
5. Activate the workflow — it runs automatically every Monday at 9:00 AM

The workflow automates the full pipeline:
1. Research keywords for "digital marketing"
2. Fetch top 5 recommended keywords
3. Generate SEO briefs for each
4. Create and send the weekly campaign report

---

## 📁 Project Structure

```
marketbot/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── main.py           # FastAPI app entry point
│   │   ├── config.py         # Pydantic BaseSettings config
│   │   ├── database.py       # SQLAlchemy async engine
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── agents/           # AI agent orchestrators (Claude API)
│   │   ├── api/routes/       # REST API endpoint handlers
│   │   ├── services/         # External service integrations
│   │   └── tasks/            # Celery background job definitions
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                 # React + Tailwind dashboard
│   ├── src/
│   │   ├── App.jsx           # Root component with routing
│   │   ├── pages/            # Dashboard, Briefs, Reports pages
│   │   ├── components/       # Reusable UI components
│   │   └── api/client.js     # Axios API client with auth
│   ├── package.json
│   ├── tailwind.config.js
│   └── Dockerfile
│
├── n8n/
│   └── marketbot_workflow.json   # Exportable N8N workflow
│
├── docker-compose.yml        # Full stack orchestration
├── .env.example              # Environment variables template
├── .github/workflows/ci.yml  # CI/CD pipeline
└── README.md                 # This file
```

---

## 🤖 AI Agents

### Keyword Agent
Chains **PyTrends** (trending queries) → **SerpAPI** (SERP competition) → **Claude AI** (analysis & scoring) → **PostgreSQL** (storage). Outputs keyword recommendations with intent, difficulty, and reasoning.

### Brief Agent
Takes a keyword + audience → calls **Claude AI** with competitive SERP context → generates a structured SEO content brief with title, meta description, H1, content outline, CTAs, and competitor angles.

### Reporter Agent
Pulls weekly metrics from the database → uses **Claude AI** to write a natural language campaign summary → formats as JSON + HTML email → delivers via **Slack webhook** + **SendGrid email**.

---

## 🔑 API Endpoints

| Method | Endpoint                        | Description                        |
|--------|----------------------------------|------------------------------------|
| POST   | `/api/v1/auth/token`            | Get JWT access token               |
| POST   | `/api/v1/keywords/research`     | Trigger keyword research           |
| GET    | `/api/v1/keywords/`             | List keywords (filterable)         |
| POST   | `/api/v1/briefs/generate`       | Generate SEO brief                 |
| GET    | `/api/v1/briefs/`               | List briefs (filterable)           |
| GET    | `/api/v1/briefs/{id}`           | Get brief details                  |
| PATCH  | `/api/v1/briefs/{id}/status`    | Update brief status                |
| POST   | `/api/v1/reports/generate`      | Generate campaign report           |
| GET    | `/api/v1/reports/`              | List reports                       |

All endpoints (except auth) require a Bearer token in the Authorization header.

---

## 🛠️ Development

### Backend only

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend only

```bash
cd frontend
npm install
npm run dev
```

### Run Celery worker

```bash
cd backend
celery -A app.tasks.celery_tasks worker --loglevel=info
```

---

## 📄 License

MIT License — build freely.
