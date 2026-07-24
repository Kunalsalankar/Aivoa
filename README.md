# AIVOA – AI-Powered Customer Complaint Management System

A production-grade **Customer Complaint Management** module for pharmaceutical **API & FDF Quality Assurance**, built for the AIVOA Full Stack Developer Assessment.

Enables QA teams to intake complaints via document upload or pasted text, automatically extract structured data using AI, and perform intelligent analysis — risk classification, root cause, CAPA, completeness checking, and duplicate detection.

Aligned with pharmaceutical QMS standards: **ICH Q7**, **ICH Q9**, **ICH Q10**, and **21 CFR Part 211**.

---

## Tech Stack

| Layer | Technology | Version / Details |
|-------|-----------|-------------------|
| **Frontend** | React | 18.3 |
| **State Management** | Redux Toolkit + React-Redux | Per assignment requirement |
| **Build Tool** | Vite | 6.x |
| **HTTP Client** | Axios | API communication |
| **File Upload** | React Dropzone | Drag & drop documents |
| **Font** | Google Inter | Loaded via Google Fonts |
| **Backend** | Python + FastAPI | 3.10+ / 0.115 |
| **Server** | Uvicorn | ASGI server |
| **ORM** | SQLAlchemy | 2.0 |
| **Validation** | Pydantic | Request/response schemas |
| **AI Framework** | LangGraph | State-machine agents |
| **LLM Provider** | Google Gemini API | `gemini-2.5-flash`, `gemini-2.5-pro`, `gemini-2.0-flash` |
| **LLM SDK** | google-generativeai + langchain-google-genai | |
| **Database** | MySQL (primary) / PostgreSQL / SQLite | SQLAlchemy unified layer |
| **MySQL Driver** | PyMySQL | For MySQL Workbench integration |
| **PostgreSQL Driver** | psycopg2-binary | Docker / production option |
| **Document Parsing** | PyPDF2, python-docx | PDF, DOCX, TXT, EML support |

> **Note on LLM:** The assignment references Groq; this implementation uses **Google Gemini** with multi-key rotation, model fallback, and per-key cooldown — suitable for production API quota management.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                 React 18 + Redux Toolkit (Vite)                   │
│  ┌─────────────────────────┐  ┌───────────────────────────────┐ │
│  │  Complaint Form         │  │  AI Complaint Intake Assistant│ │
│  │  • 4 QMS sections       │  │  • Upload / Paste / Chat      │ │
│  │  • Human review & save  │  │  • Extraction progress        │ │
│  └────────────┬────────────┘  └──────────────┬────────────────┘ │
└───────────────┼───────────────────────────────┼───────────────────┘
                │         REST API (Axios)       │
                ▼                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                              │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────────┐ │
│  │  Document   │  │  Complaint   │  │  LangGraph Agents       │ │
│  │  Parser     │  │  Service     │  │  • Extraction Agent     │ │
│  │  PDF/DOCX   │  │  CRUD        │  │  • Analysis (fast path) │ │
│  │  TXT/EML    │  │  Duplicates  │  │  • Chat Agent           │ │
│  └─────────────┘  └──────────────┘  └────────────┬────────────┘ │
└───────────────────────────────────────────────────┼───────────────┘
                                                    │
              ┌─────────────────────────────────────┼──────────────┐
              ▼                                     ▼              ▼
     ┌─────────────────┐              ┌─────────────────────────────┐
     │  MySQL / Postgres│              │  Google Gemini API          │
     │  (SQLAlchemy)    │              │  Multi-key rotation         │
     │  complaint_qms   │              │  Model fallback             │
     └─────────────────┘              └─────────────────────────────┘
```

---

## Features

### Core Workflow
- **Document Upload** — Drag & drop PDF, DOCX, TXT, EML (max 10 MB)
- **Text Paste** — Paste complaint emails directly
- **AI Extraction** — LangGraph agent extracts 14 structured fields
- **Form Auto-Population** — Human-in-the-loop review before save
- **Save Complaint** — Auto-generated IDs (`CC-YYYYMMDD-XXXXXX`)
- **AI Chat Assistant** — Context-aware Q&A about the current complaint

### Bonus AI Features
- **Complaint Completeness Checker** — Score + missing field gaps
- **AI Risk Classification** — ICH Q9-aligned assessment
- **Root Cause Recommendation** — 6M methodology
- **CAPA Recommendation** — ICH Q10 corrective/preventive actions
- **Duplicate Complaint Detection** — Batch/product/customer matching
- **Complaint Summary** — Executive summary for QA management

---

## LangGraph Implementation

Three LangGraph state machines power the AI layer:

### 1. Extraction Agent (`backend/app/agents/extraction_agent.py`)
```
extract → validate → END
```
- Extracts 14 complaint fields from unstructured text via Gemini
- Validates and normalizes severity/priority enums

### 2. Analysis Agent (`backend/app/agents/analysis_agent.py`)
```
LangGraph full pipeline (completeness → duplicates → risk → root_cause → capa → summary)
+
Fast path: run_fast_analysis() — single Gemini call for extraction endpoint (avoids timeout)
```
- Completeness and duplicate detection run locally (no LLM)
- Risk, root cause, CAPA, and summary combined in one LLM call during intake

### 3. Chat Agent (`backend/app/agents/chat_agent.py`)
```
process → END
```
- Conversational assistant with live complaint form context

### Gemini Client (`backend/app/services/llm_service.py`)
- **Multiple API keys** — comma-separated in `GEMINI_API_KEY`, auto-rotates on failure/quota
- **Per-key cooldown** — rotating to a fresh key skips unnecessary waits
- **Model fallback** — cycles through Flash → Pro → 2.0 Flash on errors

---

## Prerequisites

- **Python** 3.10+
- **Node.js** 20+
- **MySQL** 8.x + MySQL Workbench *(recommended)* OR PostgreSQL 16 OR SQLite
- **Gemini API key(s)** from [Google AI Studio](https://aistudio.google.com/apikey)

---

## Quick Start (Windows)

### 1. Configure environment

```powershell
cd backend
copy .env.example .env
```

Edit `backend\.env`:

```env
# Single or multiple comma-separated keys
GEMINI_API_KEY=your_key_1,your_key_2,your_key_3
GEMINI_MODELS=models/gemini-2.5-flash,models/gemini-2.5-pro,models/gemini-2.0-flash
GEMINI_COOLDOWN_SECONDS=5

# MySQL (MySQL Workbench)
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/complaint_qms

CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### 2. Create MySQL database (Workbench)

Open MySQL Workbench → connect → run:

```sql
CREATE DATABASE IF NOT EXISTS complaint_qms;
```

### 3. Install dependencies

**Backend:**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Frontend:**
```powershell
cd frontend
npm install
```

### 4. Run the application

**Terminal 1 — Backend:**
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```powershell
cd frontend
npm run dev
```

**Or use the start script:**
```powershell
.\start.bat
```

### 5. Open the app

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:5173 |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

---

## Database Options

| Database | Connection String | Use Case |
|----------|-------------------|----------|
| **MySQL** | `mysql+pymysql://root:pass@127.0.0.1:3306/complaint_qms` | MySQL Workbench, assessment |
| **PostgreSQL** | `postgresql://postgres:postgres@localhost:5432/complaint_qms` | Docker / production |
| **SQLite** | `sqlite:///./complaint_qms.db` | Quick local dev, no install |

Tables (`complaints`, `chat_messages`) are **auto-created** on backend startup. No manual migrations required.

---

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Single or comma-separated Gemini keys | `key1,key2,key3` |
| `GEMINI_MODELS` | Comma-separated model list | `models/gemini-2.5-flash,...` |
| `GEMINI_COOLDOWN_SECONDS` | Per-key cooldown between calls | `5` |
| `DATABASE_URL` | SQLAlchemy database URL | See table above |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173` |

---

## Demo Workflow

1. Open http://localhost:5173
2. Click **Paste Complaint Text / Email** or upload from `sample_documents/`
3. Wait 30–90 seconds for AI extraction
4. Review auto-populated form (left panel)
5. Check AI Analysis — risk, root cause, CAPA, completeness (right panel)
6. Ask the AI assistant a question in chat
7. Click **Save Complaint**
8. Verify in MySQL Workbench: `complaint_qms` → `complaints` → Select Rows

### Sample test files
- `sample_documents/complaint_metformin_api.txt` — API quality defect
- `sample_documents/complaint_amoxicillin_fdf.txt` — FDF packaging defect

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check + key/model count |
| POST | `/api/complaints/extract/document` | Extract from uploaded file |
| POST | `/api/complaints/extract/text` | Extract from pasted text |
| POST | `/api/complaints/` | Create / save complaint |
| GET | `/api/complaints/` | List all complaints |
| GET | `/api/complaints/{id}` | Get complaint by ID |
| PUT | `/api/complaints/{id}` | Update complaint |
| POST | `/api/complaints/check-duplicates` | Check for duplicates |
| POST | `/api/complaints/chat` | Chat with AI assistant |

---

## Project Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── agents/              # LangGraph AI agents
│   │   │   ├── extraction_agent.py
│   │   │   ├── analysis_agent.py
│   │   │   └── chat_agent.py
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── routers/             # FastAPI route handlers
│   │   ├── services/            # LLM, document parser, complaint logic
│   │   ├── config.py            # Environment settings
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   └── main.py              # FastAPI entry point
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # React UI components
│   │   │   ├── ComplaintForm.jsx
│   │   │   ├── AIAssistant.jsx
│   │   │   ├── AIAnalysisPanel.jsx
│   │   │   └── PasteModal.jsx
│   │   ├── store/               # Redux Toolkit slices
│   │   ├── services/            # Axios API client
│   │   ├── App.jsx
│   │   └── index.css            # Inter font + enterprise styling
│   ├── package.json
│   └── vite.config.js
├── sample_documents/            # Demo complaint files
├── docker-compose.yml           # PostgreSQL + backend + frontend
├── start.bat / start.ps1        # Windows quick-start scripts
├── HOW_TO_RUN.md                # Detailed setup guide
└── README.md
```

---

## Design Decisions

1. **LangGraph state machines** — Structured, testable AI pipelines with clear node boundaries for extraction, validation, and analysis.

2. **Human-in-the-loop** — AI extracts and suggests; QA staff review and save. Form fields remain editable, aligning with GMP and 21 CFR Part 11 principles.

3. **Multi-key Gemini rotation** — Multiple API keys with per-key cooldown and model fallback handle quota limits without blocking the user.

4. **Fast analysis path** — Extraction endpoint uses 2 LLM calls (extract + combined analysis) instead of 6 sequential calls to prevent frontend timeouts.

5. **Database flexibility** — SQLAlchemy abstraction supports MySQL (Workbench), PostgreSQL (Docker), and SQLite (dev) via a single `DATABASE_URL` change.

6. **Redux centralized state** — Syncs form fields, AI extraction results, analysis panel, and chat context in one store.

---

## Docker (PostgreSQL)

```powershell
$env:GEMINI_API_KEY="your_key"
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `timeout exceeded` | Restart backend after `.env` fix; wait 30–90s for extraction |
| `api_keys_configured: 0` | Fix `GEMINI_API_KEY` in `backend\.env` (comma-separated, one line per var) |
| MySQL connection error | Verify password in `DATABASE_URL`; ensure MySQL service is running |
| Tables not in Workbench | Start backend once, then refresh Schemas panel |
| CORS error | Frontend must run on port 5173 |

---

## License

Built for **AIVOA Technical Assessment – Round 1**.
