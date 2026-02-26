# Financial Document Analyzer

A comprehensive financial document analysis system that processes corporate reports, financial statements, and investment documents using AI-powered analysis agents built with **CrewAI** and **Google Gemini**.

**V2 Features:** Async job queue (Celery + Redis) and persistent result storage (SQLite).

## Setup

### 1. Install Dependencies
```sh
pip install -r requirements.txt
```

### 2. Start Redis (required for job queue)
```sh
docker-compose up -d redis
```
This spins up Redis on `localhost:6379`. Use `docker-compose up -d` to also run the worker and API in Docker (see [Docker Deployment](#docker-deployment)).

### 3. Configure API Keys
Create a `.env` file in the project root (see `.env.example`):
```
GOOGLE_API_KEY=your_google_api_key_here
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=sqlite:///./analysis_results.db
```
- **Google API Key**: Get free from [Google AI Studio](https://aistudio.google.com/apikey)

### 4. Start the Celery Worker (in a separate terminal)
```sh
celery -A celery_app worker --loglevel=info
```

### 5. Start the FastAPI Server
```sh
python main.py
```
Server starts at `http://localhost:8000`

---

## API Endpoints

### Health Check
```
GET /
Response: {"message": "Financial Document Analyzer API is running", "version": "2.0.0"}
```

### Submit Analysis Job (Async)
```
POST /analyze
Content-Type: multipart/form-data
Parameters:
  - file: PDF file (required)
  - query: Analysis question (optional)

Response 202:
{
  "status": "queued",
  "job_id": "uuid-string",
  "message": "Analysis submitted. Poll GET /status/{job_id} for results.",
  "filename": "report.pdf"
}
```

### Poll Job Status
```
GET /status/{job_id}
Response:
{
  "job_id": "...",
  "status": "pending | processing | completed | failed",
  "filename": "report.pdf",
  "query": "...",
  "analysis": "... (when completed)",
  "error": "... (when failed)"
}
```

### Get Full Result
```
GET /result/{job_id}
Response: Full analysis text for a completed job
```

### Analysis History
```
GET /history?limit=20
Response: List of past analysis jobs with status
```

## Docker Deployment

To run the entire stack (Redis + Celery worker + FastAPI) in Docker:
```sh
# Copy and fill in your API key
copy .env.example .env
# Edit .env with your GOOGLE_API_KEY

docker-compose up --build
```
API available at `http://localhost:8000`.

---

## Architecture

```
Client
  │
  ▼
FastAPI (main.py)
  │  POST /analyze → saves job to SQLite → pushes task to Redis queue → returns job_id (202)
  │  GET  /status  → reads job status from SQLite
  │  GET  /history → queries SQLite for past jobs
  ▼
Redis Queue (Celery broker)
  │
  ▼
Celery Worker (worker.py)
  │  Runs CrewAI crew: Verifier → Analyst → Advisor → Risk
  │  Saves result to SQLite + outputs/ folder
  ▼
SQLite DB (analysis_results.db)
```

### CrewAI Agent Pipeline (Sequential)

| Agent | Role | Purpose |
|-------|------|---------|
| **Verifier** | Document Verifier | Validates uploaded file is a legitimate financial document |
| **Financial Analyst** | Senior Analyst | Extracts key metrics, trends, and financial health indicators |
| **Investment Advisor** | Certified Advisor | Provides compliant investment recommendations |
| **Risk Assessor** | Risk Specialist | Identifies and quantifies financial risks |

---

## Bugs Found & Fixes

### crew_runner.py (1 bug — introduced during bonus work)

| # | Bug | Fix |
|---|-----|-----|
| 1 | `worker.py` used `from main import run_crew`, but `main.py` imports from `worker.py` at the top level — a circular import that crashes at startup | Extracted `run_crew` into `crew_runner.py`; both `main.py` and `worker.py` import from it with no cycle |

### tools.py (5 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | `from crewai_tools import tools` — wrong import name | Changed to `from crewai.tools import tool` |
| 2 | `SerperDevTool` imported from wrong submodule | Removed (incompatible with crewai 0.130.0 on Python 3.13) |
| 3 | Tools defined as `async` class methods | Converted to sync standalone `@tool`-decorated functions |
| 4 | `Pdf(file_path=path).load()` — `Pdf` class undefined | Replaced with `PyPDFLoader` from `langchain_community` |
| 5 | Missing type hints on tool function parameters | Added proper type annotations |

### agents.py (8 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | `from crewai.agents import Agent` — wrong import path | Changed to `from crewai import Agent` |
| 2 | `llm = llm` — self-referential undefined variable | Initialized `ChatGoogleGenerativeAI(model="gemini-2.0-flash")` |
| 3 | `tool=` — wrong keyword (singular) | Changed to `tools=` (list) |
| 4 | `max_iter=1` — too restrictive | Increased to `max_iter=5` |
| 5 | `max_rpm=1` — one request per minute is unusable | Increased to `max_rpm=10` |
| 6 | All agent goals were unprofessional/unethical | Rewrote with professional, compliant descriptions |
| 7 | All agent backstories encouraged fabrication | Rewrote with realistic professional backgrounds |
| 8 | Verifier had `allow_delegation=True` | Changed to `False` — verifier should not delegate |

### task.py (8 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | Main analysis description tells agent to make things up | Rewrote with professional analysis instructions |
| 2 | Expected output requests fake URLs and contradictions | Rewrote with proper report format |
| 3 | Investment task description is unethical | Rewrote professionally |
| 4 | Investment expected output requests dangerous advice | Rewrote professionally |
| 5 | Risk task description ignores real risk factors | Rewrote professionally |
| 6 | Risk expected output recommends dangerous strategies | Rewrote professionally |
| 7 | All tasks assigned to `financial_analyst` instead of correct agents | Fixed: `investment_advisor`, `risk_assessor`, `verifier` |
| 8 | `{file_path}` not referenced in any task description | Added so agents read the actual uploaded file |

### main.py (5 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | `analyze_financial_document` name shadows imported task | Renamed import to `analysis_task`, endpoint to `analyze_document_endpoint` |
| 2 | Crew only uses 1 agent | Added all 4 agents |
| 3 | Crew only uses 1 task | Added all 4 tasks in correct order |
| 4 | `file_path` parameter not passed to crew kickoff | Added to kickoff input dict |
| 5 | `import asyncio` — unused import | Removed |

### requirements.txt (7 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | Missing `python-dotenv` | Added |
| 2 | Missing `langchain-community` | Added |
| 3 | Missing `langchain-google-genai` | Added |
| 4 | Missing `pypdf` | Added |
| 5 | Missing `python-multipart` | Added |
| 6 | Missing `uvicorn` | Added |
| 7 | Version conflicts with Python 3.13 | Relaxed pins for compatibility |

### README.md (2 bugs)

| # | Bug | Fix |
|---|-----|-----|
| 1 | `pip install -r requirement.txt` — typo | Fixed to `requirements.txt` |
| 2 | "You're All **Not** Set!" | Fixed to "You're All Set!" |

---

## Expected Features
- ✅ Upload financial documents (PDF format)
- ✅ AI-powered financial analysis
- ✅ Investment recommendations
- ✅ Risk assessment
- ✅ Document verification
- ✅ **Bonus: Async queue worker (Celery + Redis)**
- ✅ **Bonus: Database integration (SQLite + SQLAlchemy)**
