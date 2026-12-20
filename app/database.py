from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Local SQLite file for Phase 1; in production/Phase 3 this swaps to PostgreSQL.
DATABASE_URL = "sqlite:///./payments.db"

# check_same_thread=False is required for SQLite when FastAPI handles requests across threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Factory for creating short-lived DB sessions per request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all ORM table models inherit from.
Base = declarative_base()


def get_db():
    """Yield one DB session per request and always close it when the request ends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()