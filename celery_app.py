import os
from dotenv import load_dotenv
load_dotenv()

from celery import Celery

# Redis is used as both the message broker (job queue) and result backend.
# The broker receives tasks submitted by FastAPI.
# The backend stores task results so the status endpoint can retrieve them.
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "financial_analyzer",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["worker"]   # tells Celery where to find task definitions
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Keep results in Redis for 24 hours
    result_expires=86400,
)
