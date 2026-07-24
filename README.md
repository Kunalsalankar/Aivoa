# AIVOA – AI-Powered Customer Complaint Management System

A production-grade Customer Complaint Management module for pharmaceutical API & FDF Quality Assurance, built for the AIVOA Full Stack Developer Assessment.

## Overview

This system enables QA teams to intake customer complaints via document upload or pasted text, automatically extract structured complaint data using AI, and perform intelligent analysis including risk classification, root cause recommendations, CAPA suggestions, completeness checking, and duplicate detection.

Built following pharmaceutical QMS standards aligned with **ICH Q7**, **ICH Q9**, **ICH Q10**, and **21 CFR Part 211**.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    React Frontend (Redux)                    │
│  ┌─────────────────────┐  ┌──────────────────────────────┐ │
│  │  Complaint Form     │  │  AI Intake Assistant         │ │
│  │  (4 Sections)       │  │  Upload / Paste / Chat       │ │
│  └─────────┬───────────┘  └──────────────┬───────────────┘ │
└────────────┼──────────────────────────────┼─────────────────┘
             │                              │
             ▼                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                           │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────┐ │
│  │ Document     │  │ Complaint    │  │ LangGraph Agents  │ │
│  │ Parser       │  │ Service      │  │                   │ │
│  │ PDF/DOCX/EML │  │ CRUD + Dupes │  │ • Extraction      │ │
│  └──────────────┘  └──────────────┘  │ • Analysis        │ │
│                                       │ • Chat            │ │
│                                       └─────────┬─────────┘ │
└─────────────────────────────────────────────────┼───────────┘
                                                  │
                    ┌─────────────────────────────┼───────────┐
                    ▼                             ▼           ▼
            ┌──────────────┐          ┌──────────────┐  ┌─────────┐
            │ PostgreSQL   │          │ Gemini API   │  │ Gemini  │
            │ Database     │          │ 2.5 Flash    │  │ 2.5 Pro │
            └──────────────┘          └──────────────┘  └─────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit, Vite |
| Backend | Python 3.12, FastAPI |
| AI Framework | LangGraph |
| LLM | Google Gemini (2.5 Flash, 2.5 Pro, 2.0 Flash) |
| Database | PostgreSQL 16 |
| Font | Google Inter |

## Features

### Core Workflow
- **Document Upload**: Drag & drop PDF, DOCX, TXT, EML files (max 10MB)
- **Text Paste**: Paste complaint emails or text directly
- **AI Extraction**: LangGraph agent extracts 14 structured fields from unstructured documents
- **Form Auto-Population**: Extracted data populates the complaint form for human review
- **Save Complaint**: Persist to PostgreSQL with auto-generated complaint numbers (CC-YYYYMMDD-XXXXXX)
- **AI Chat Assistant**: Context-aware Q&A about the current complaint

### Bonus AI Features
- **Complaint Completeness Checker**: Scores form completeness with gap identification
- **AI Risk Classification**: ICH Q9-aligned risk assessment
- **Root Cause Recommendation**: 6M methodology analysis
- **CAPA Recommendation**: Corrective & Preventive Action plans per ICH Q10
- **Duplicate Complaint Detection**: Batch/product/customer matching
- **Complaint Summary**: Executive summary for QA management review

## LangGraph Implementation

Three LangGraph state machines power the AI workflow:

### 1. Extraction Agent (`extraction_agent.py`)
```
extract → validate → END
```
- Extracts 14 complaint fields from raw text using Gemini
- Validates and normalizes severity/priority values

### 2. Analysis Agent (`analysis_agent.py`)
```
completeness → duplicates → risk → root_cause → capa → summary → END
```
- Sequential pipeline for all bonus AI features
- Uses existing complaints for duplicate detection

### 3. Chat Agent (`chat_agent.py`)
```
process → END
```
- Context-aware conversational assistant with complaint form data

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or Docker)
- Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 1. Clone & Configure

```bash
git clone <your-repo-url>
cd project

# Backend environment
cp backend/.env.example backend/.env
# Edit backend/.env and set your GEMINI_API_KEY
```

### 2. Option A: Docker (Recommended)

```bash
# Set your Gemini API key
export GEMINI_API_KEY=your_key_here

docker-compose up --build
```

Access:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 2. Option B: Manual Setup

**Database:**
```bash
# Start PostgreSQL and create database
createdb complaint_qms
```

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/complaint_qms` |
| `GEMINI_API_KEY` | Google Gemini API key | (required) |
| `GEMINI_MODELS` | Comma-separated model list | `models/gemini-2.5-flash,models/gemini-2.5-pro,models/gemini-2.0-flash` |
| `GEMINI_COOLDOWN_SECONDS` | Rate limit cooldown between API calls | `50` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173` |

## Demo Workflow

1. Open http://localhost:5173
2. Upload a sample complaint from `sample_documents/` (or paste text)
3. Watch the extraction progress bar as AI analyzes the document
4. Review auto-populated form fields on the left panel
5. Check AI Analysis results (risk, root cause, CAPA, completeness)
6. Ask the AI assistant questions about the complaint
7. Edit any fields as needed and click **Save Complaint**

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/complaints/extract/document` | Extract from uploaded file |
| POST | `/api/complaints/extract/text` | Extract from pasted text |
| POST | `/api/complaints/` | Create complaint |
| GET | `/api/complaints/` | List complaints |
| GET | `/api/complaints/{id}` | Get complaint by ID |
| PUT | `/api/complaints/{id}` | Update complaint |
| POST | `/api/complaints/check-duplicates` | Check for duplicates |
| POST | `/api/complaints/chat` | Chat with AI assistant |

## Project Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph AI agents
│   │   │   ├── extraction_agent.py
│   │   │   ├── analysis_agent.py
│   │   │   └── chat_agent.py
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── routers/         # API routes
│   │   ├── services/        # Business logic
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── store/           # Redux store & slices
│   │   ├── services/        # API client
│   │   └── App.jsx
│   ├── package.json
│   └── Dockerfile
├── sample_documents/        # Demo complaint files
├── docker-compose.yml
└── README.md
```

## Design Decisions

1. **LangGraph over simple LLM calls**: State machines provide structured, testable AI pipelines with clear node boundaries for extraction, validation, and analysis.

2. **Human-in-the-loop**: AI extracts and suggests; humans review and save. Form fields remain editable after extraction, aligning with GMP requirements.

3. **Model rotation with cooldown**: Respects Gemini rate limits via configurable cooldown and automatic model fallback across Flash/Pro variants.

4. **Pharmaceutical domain modeling**: Complaint schema mirrors real QMS modules with severity, priority, batch tracking, and AI analysis fields stored alongside the record.

5. **Redux for form state**: Centralized state management enables seamless sync between AI extraction results, form edits, and chat context.

## License

Built for AIVOA Technical Assessment – Round 1.
