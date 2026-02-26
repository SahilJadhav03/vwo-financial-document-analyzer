"""
Standalone crew execution module.

Separated from main.py to break the circular import between main.py and worker.py:
  main.py  → imports worker.analyze_document_task (Celery task)
  worker.py → needs run_crew

If run_crew lived in main.py, worker.py importing it would re-import main.py, which
re-imports worker.py — a circular dependency that breaks at runtime.
By placing run_crew here, both main.py and worker.py import from crew_runner.py
with no cycle.
"""

from crewai import Crew, Process

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import (
    analyze_financial_document as analysis_task,
    investment_analysis,
    risk_assessment,
    verification,
)


def run_crew(query: str, file_path: str = "data/sample.pdf"):
    """Run the full multi-agent CrewAI crew against a financial document."""
    financial_crew = Crew(
        agents=[financial_analyst, verifier, investment_advisor, risk_assessor],
        tasks=[verification, analysis_task, investment_analysis, risk_assessment],
        process=Process.sequential,
    )
    result = financial_crew.kickoff({"query": query, "file_path": file_path})
    return result
