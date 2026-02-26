import os
from datetime import datetime

from celery_app import celery_app
from database import SessionLocal, AnalysisResult

@celery_app.task(bind=True, name="worker.analyze_document_task")
def analyze_document_task(self, job_id: str, query: str, file_path: str, filename: str):
    """
    Celery background task that runs the full CrewAI crew.
    Imported here (not at module top level) to avoid circular imports
    and to keep the worker process lightweight at startup.
    """
    db = SessionLocal()
    try:
        # Update DB: mark as processing
        job = db.query(AnalysisResult).filter(AnalysisResult.job_id == job_id).first()
        if job:
            job.status = "processing"
            job.updated_at = datetime.utcnow()
            db.commit()

        # Run the full CrewAI analysis
        from crew_runner import run_crew
        result = run_crew(query=query, file_path=file_path)
        result_str = str(result)

        # Save output file
        os.makedirs("outputs", exist_ok=True)
        output_file = f"outputs/analysis_{job_id}.txt"
        with open(output_file, "w", encoding="utf-8") as out:
            out.write(f"File: {filename}\n")
            out.write(f"Query: {query}\n")
            out.write(f"{'='*60}\n\n")
            out.write(result_str)

        # Update DB: mark as completed
        if job:
            job.status = "completed"
            job.result = result_str
            job.updated_at = datetime.utcnow()
            db.commit()

        return {"status": "completed", "result": result_str, "output_file": output_file}

    except Exception as e:
        # Update DB: mark as failed
        job = db.query(AnalysisResult).filter(AnalysisResult.job_id == job_id).first()
        if job:
            job.status = "failed"
            job.error = str(e)
            job.updated_at = datetime.utcnow()
            db.commit()
        raise

    finally:
        # Clean up the uploaded file regardless of success/failure
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        db.close()
