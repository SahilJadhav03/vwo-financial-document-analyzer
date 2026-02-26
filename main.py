from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
import os
import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from database import init_db, get_db, AnalysisResult
from crew_runner import run_crew
from worker import analyze_document_task

app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis with async job queue and persistent storage.",
    version="2.0.0"
)

# Initialize DB tables on startup
@app.on_event("startup")
def startup_event():
    init_db()



# ─── Health Check ──────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running", "version": "2.0.0"}


# ─── Async Analysis (Queue-backed) ─────────────────────────────────────────────

@app.post("/analyze", tags=["Analysis"])
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    db: Session = Depends(get_db)
):
    """
    Submit a financial document for AI analysis.
    Returns a job_id immediately — use GET /status/{job_id} to poll result.
    The analysis runs asynchronously via Celery workers.
    """
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"

    try:
        os.makedirs("data", exist_ok=True)

        # Save uploaded file for the worker to process
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        if query == "" or query is None:
            query = "Analyze this financial document for investment insights"

        # Persist the job record to the database with status=pending
        job = AnalysisResult(
            job_id=file_id,
            filename=file.filename,
            query=query.strip(),
            status="pending",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(job)
        db.commit()

        # Submit the analysis task to the Celery queue (non-blocking)
        analyze_document_task.apply_async(
            args=[file_id, query.strip(), file_path, file.filename],
            task_id=file_id
        )

        return JSONResponse(status_code=202, content={
            "status": "queued",
            "job_id": file_id,
            "message": "Analysis submitted. Poll GET /status/{job_id} for results.",
            "filename": file.filename
        })

    except Exception as e:
        # Clean up file if submission itself failed
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Failed to queue analysis: {str(e)}")


# ─── Job Status ─────────────────────────────────────────────────────────────────

@app.get("/status/{job_id}", tags=["Analysis"])
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """
    Poll the status of an analysis job.
    Status values: pending → processing → completed | failed
    """
    job = db.query(AnalysisResult).filter(AnalysisResult.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")

    response = {
        "job_id": job.job_id,
        "filename": job.filename,
        "query": job.query,
        "status": job.status,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "updated_at": job.updated_at.isoformat() if job.updated_at else None,
    }

    if job.status == "completed":
        response["analysis"] = job.result
    elif job.status == "failed":
        response["error"] = job.error

    return response


# ─── Analysis History ───────────────────────────────────────────────────────────

@app.get("/history", tags=["History"])
async def get_analysis_history(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Retrieve past analysis jobs from the database, most recent first.
    """
    jobs = (
        db.query(AnalysisResult)
        .order_by(AnalysisResult.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "total": len(jobs),
        "jobs": [
            {
                "job_id": j.job_id,
                "filename": j.filename,
                "query": j.query,
                "status": j.status,
                "created_at": j.created_at.isoformat() if j.created_at else None,
            }
            for j in jobs
        ]
    }


# ─── Retrieve Single Result ─────────────────────────────────────────────────────

@app.get("/result/{job_id}", tags=["History"])
async def get_analysis_result(job_id: str, db: Session = Depends(get_db)):
    """Retrieve the full analysis result for a completed job."""
    job = db.query(AnalysisResult).filter(AnalysisResult.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    if job.status != "completed":
        raise HTTPException(status_code=400, detail=f"Job is not completed yet (status: {job.status})")

    return {
        "job_id": job.job_id,
        "filename": job.filename,
        "query": job.query,
        "analysis": job.result,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.updated_at.isoformat() if job.updated_at else None,
    }


if __name__ == "__main__":
    import uvicorn
    # Bug fix: `uvicorn.run(app, ..., reload=True)` fails — reload=True requires import string
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)