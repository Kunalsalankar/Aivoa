# How to Run – AIVOA Complaint Management System

## Prerequisites

- **Python 3.10+**
- **Node.js 20+**
- **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey)

Optional (for PostgreSQL mode):
- **Docker Desktop** OR locally installed PostgreSQL

---

## Step 1: Configure Environment

```powershell
cd "C:\Users\kunal salankar\Downloads\project\backend"
copy .env.example .env
```

Open `backend\.env` and set your Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODELS=models/gemini-2.5-flash,models/gemini-2.5-pro,models/gemini-2.0-flash
GEMINI_COOLDOWN_SECONDS=50
DATABASE_URL=sqlite:///./complaint_qms.db
```

> **Tip:** SQLite mode works out of the box — no database install needed. For PostgreSQL, change `DATABASE_URL` and start Postgres first.

---

## Step 2: Install Dependencies (first time only)

**Backend:**
```powershell
cd "C:\Users\kunal salankar\Downloads\project\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Frontend:**
```powershell
cd "C:\Users\kunal salankar\Downloads\project\frontend"
npm install
```

---

## Step 3: Start the Application

Open **two separate terminals**:

### Terminal 1 – Backend (port 8000)
```powershell
cd "C:\Users\kunal salankar\Downloads\project\backend"
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

### Terminal 2 – Frontend (port 5173)
```powershell
cd "C:\Users\kunal salankar\Downloads\project\frontend"
npm run dev
```

---

## Step 4: Open the App

| Service   | URL |
|-----------|-----|
| **App UI** | http://localhost:5173 |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

---

## Quick Start Script (Windows)

From the project root, double-click `start.bat` or run:

```powershell
cd "C:\Users\kunal salankar\Downloads\project"
.\start.ps1
```

Make sure `backend\.env` has your Gemini API key before running.

---

## Demo Workflow

1. Open http://localhost:5173
2. **Upload** a sample file from `sample_documents\` OR click **Paste Complaint Text / Email**
3. Wait for AI extraction (progress bar on the right)
4. Review auto-filled form fields on the left
5. Check **AI Analysis** (risk, root cause, CAPA, completeness, duplicates)
6. Ask the AI assistant questions in the chat
7. Edit fields if needed → click **Save Complaint**

### Sample test files
- `sample_documents\complaint_metformin_api.txt` – API quality complaint
- `sample_documents\complaint_amoxicillin_fdf.txt` – FDF packaging complaint

---

## Option: MySQL + MySQL Workbench

Yes, you can use **MySQL Workbench** to view and manage the database.

### Step 1: Install MySQL
- Download [MySQL Community Server](https://dev.mysql.com/downloads/mysql/)
- Install **MySQL Workbench** (usually included with MySQL installer)
- Remember the **root password** you set during install

### Step 2: Create the database in MySQL Workbench
1. Open MySQL Workbench
2. Connect to `Local instance MySQL` (localhost:3306)
3. Run this SQL:

```sql
CREATE DATABASE complaint_qms;
```

### Step 3: Configure backend `.env`

```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/complaint_qms
```

Replace `YOUR_MYSQL_PASSWORD` with your MySQL root password.

### Step 4: Install MySQL driver (first time only)

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install pymysql
```

### Step 5: Start the backend

```powershell
uvicorn app.main:app --reload --port 8000
```

Tables (`complaints`, `chat_messages`) are **created automatically** on first start.

### Step 6: View data in MySQL Workbench
1. Open MySQL Workbench → connect to localhost
2. Select `complaint_qms` database in the left panel
3. Click **Tables** → right-click → **Select Rows** to see saved complaints

---

## Option: Run with Docker + PostgreSQL

```powershell
cd "C:\Users\kunal salankar\Downloads\project"

# Set Gemini key (PowerShell)
$env:GEMINI_API_KEY="your_gemini_api_key_here"

docker compose up --build
```

Then open http://localhost:5173

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `GEMINI_API_KEY` error | Add your key in `backend\.env` |
| Backend won't start | Activate venv: `.\venv\Scripts\Activate.ps1` |
| Frontend blank page | Ensure backend is running on port 8000 |
| Extraction slow | Normal — Gemini cooldown is 50s between calls |
| PostgreSQL connection failed | Use SQLite: `DATABASE_URL=sqlite:///./complaint_qms.db` |
| CORS error | Ensure frontend runs on port 5173 |

---

## Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| Frontend | React + Redux Toolkit + Vite |
| Backend | Python FastAPI |
| AI | LangGraph + Google Gemini |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Font | Google Inter |
