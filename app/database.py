import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load .env if present
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hedoniq.db")
MEDIA_DIR = os.getenv("MEDIA_DIR", "media")

# Ensure media directory exists
Path(MEDIA_DIR).mkdir(parents=True, exist_ok=True)

# SQLite needs this flag when used with FastAPI in threaded mode
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
