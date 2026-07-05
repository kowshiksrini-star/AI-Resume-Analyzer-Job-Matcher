from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.core.config import settings
from backend.app.database.base import Base

# Create DB Engine. For SQLite, allow multi-threading check bypass.
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Initialize DB and create tables if they do not exist."""
    # Import models here to register metadata
    from backend.app.models.user import User
    from backend.app.models.resume import Resume
    from backend.app.models.job import Job
    from backend.app.models.analysis import Analysis

    Base.metadata.create_all(bind=engine)
