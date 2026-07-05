from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.core.exceptions import AppException, app_exception_handler
from backend.app.database.session import init_db, SessionLocal
from backend.app.models.user import User
from backend.app.core.security import get_password_hash
from backend.app.api.auth import router as auth_router
from backend.app.api.endpoints import router as main_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle context manager to boot up DB and seed default demo accounts."""
    # 1. Initialize SQLite Database
    init_db()
    
    # 2. Check and Seed default demo user
    db = SessionLocal()
    try:
        demo = db.query(User).filter(User.username == "demo_user").first()
        if not demo:
            demo_user = User(
                username="demo_user",
                email="demo@example.com",
                hashed_password=get_password_hash("password123")
            )
            db.add(demo_user)
            db.commit()
    finally:
        db.close()
        
    yield


app = FastAPI(
    title="AI Resume Analyzer & Job Matcher API",
    description="Production-grade FastAPI endpoints supporting resume uploads, parsing, matching, cover letter generation, and aggregate analytics.",
    version="1.0.0",
    lifespan=lifespan
)

# Set CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production-level apps, specify explicit domains.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register custom global exception handlers
app.add_exception_handler(AppException, app_exception_handler)


# Health Check Endpoints
@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
@app.get("/api/v1/health", status_code=status.HTTP_200_OK, tags=["Health"])
def health_check():
    """Verify application health and database connection status."""
    db = SessionLocal()
    try:
        # Quick database query test
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    finally:
        db.close()
        
    return {
        "status": "online" if db_status == "healthy" else "degraded",
        "database": db_status,
        "api_version": "1.0.0"
    }


# Include Routers
app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(main_router, prefix="/api/v1", tags=["Analysis Operations"])
