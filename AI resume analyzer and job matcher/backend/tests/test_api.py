import io
import json
import pytest
import docx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.main import app
from backend.app.api.deps import get_db
from backend.app.database.base import Base
from backend.app.models.user import User
from backend.app.models.resume import Resume
from backend.app.models.job import Job
from backend.app.models.analysis import Analysis

from sqlalchemy.pool import StaticPool

# Setup in-memory SQLite database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def auth_header(client):
    """Fixture to sign up and login a test user, returning the authorization bearer header."""
    user_data = {"username": "apitestuser", "email": "api@test.com", "password": "password123"}
    client.post("/api/v1/auth/signup", json=user_data)
    
    login_response = client.post(
        "/api/v1/auth/token",
        data={"username": "apitestuser", "password": "password123"}
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["api_version"] == "1.0.0"


def test_analyze_and_flow(client, auth_header):
    # 1. Create a real in-memory docx file
    doc = docx.Document()
    doc.add_heading("Jane Dev", level=0)
    doc.add_paragraph("jane.dev@example.com | +1-202-555-0143")
    doc.add_heading("Skills", level=1)
    doc.add_paragraph("Python, FastAPI, SQL, Docker, PostgreSQL")
    
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    
    # 2. Upload and analyze
    upload_data = {
        "job_title": "Python Engineer",
        "company": "Tech Corp",
        "job_description": "Looking for a Python Developer experienced with FastAPI, SQL databases, and Docker containerization."
    }
    
    response = client.post(
        "/api/v1/analyze",
        headers=auth_header,
        files={"resume": ("jane_dev_resume.docx", file_stream, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        data=upload_data
    )
    assert response.status_code == 201
    analysis = response.json()
    
    assert "id" in analysis
    assert analysis["match_score"] > 10.0
    assert analysis["ats_score"] > 30.0
    assert "python" in analysis["analysis_results"]["matching_skills"]
    assert analysis["resume"]["filename"] == "jane_dev_resume.docx"
    assert analysis["job"]["company"] == "Tech Corp"
    
    analysis_id = analysis["id"]
    
    # 3. Retrieve history
    history_response = client.get("/api/v1/history", headers=auth_header)
    assert history_response.status_code == 200
    history = history_response.json()
    assert len(history) == 1
    assert history[0]["id"] == analysis_id
    assert history[0]["company"] == "Tech Corp"
    
    # 4. Retrieve single analysis by ID
    detail_response = client.get(f"/api/v1/analysis/{analysis_id}", headers=auth_header)
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["id"] == analysis_id
    assert detail["cover_letter"] != ""
    assert "easy" in detail["interview_questions"]
    
    # 5. Fetch statistics
    stats_response = client.get("/api/v1/stats", headers=auth_header)
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_resumes"] == 1
    assert stats["total_analyses"] == 1
    assert len(stats["top_skills"]) > 0
    
    # 6. Export report - JSON
    export_json = client.get(f"/api/v1/analysis/{analysis_id}/export?format=json", headers=auth_header)
    assert export_json.status_code == 200
    assert export_json.headers["content-type"] == "application/json"
    
    # Export report - CSV
    export_csv = client.get(f"/api/v1/analysis/{analysis_id}/export?format=csv", headers=auth_header)
    assert export_csv.status_code == 200
    assert "text/csv" in export_csv.headers["content-type"]
    
    # Export report - PDF
    export_pdf = client.get(f"/api/v1/analysis/{analysis_id}/export?format=pdf", headers=auth_header)
    assert export_pdf.status_code == 200
    assert export_pdf.headers["content-type"] == "application/pdf"
    
    # 7. Delete analysis
    delete_response = client.delete(f"/api/v1/analysis/{analysis_id}", headers=auth_header)
    assert delete_response.status_code == 200
    assert delete_response.json()["success"] is True
    
    # Check deletion in history
    history_after = client.get("/api/v1/history", headers=auth_header).json()
    assert len(history_after) == 0
