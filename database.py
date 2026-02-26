import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

# Using SQLite for zero-configuration local storage.
# For production, swap DATABASE_URL for PostgreSQL or MySQL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./analysis_results.db")

# connect_args={"check_same_thread": False} is required for SQLite with FastAPI
# (SQLite prohibits cross-thread use by default). Postgres/MySQL don't need it.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class AnalysisResult(Base):
    """Stores every analysis job — submitted, in-progress, and completed."""
    __tablename__ = "analysis_results"

    job_id     = Column(String, primary_key=True, index=True)
    filename   = Column(String)
    query      = Column(Text)
    status     = Column(String, default="pending")   # pending | processing | completed | failed
    result     = Column(Text, nullable=True)
    error      = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_db():
    """Create all tables if they don't exist yet."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a DB session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
