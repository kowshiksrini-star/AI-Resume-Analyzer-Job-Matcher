import pytest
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

# Setup in-memory SQLite database for test runs
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Fixture to create and clean up an in-memory database for each test execution."""
    # Ensure tables are registered
    from backend.app.models.user import User
    from backend.app.models.resume import Resume
    from backend.app.models.job import Job
    from backend.app.models.analysis import Analysis
    
    print("Registered tables in Base.metadata:", Base.metadata.tables.keys())
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    from sqlalchemy import text
    tables = db.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).all()
    print("Actual tables in database:", tables)
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Fixture to override db dependency injection and yield fastapi TestClient."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_signup(client):
    response = client.post(
        "/api/v1/auth/signup",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data


def test_signup_existing_username(client):
    # First signup
    client.post(
        "/api/v1/auth/signup",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    # Second signup with same username
    response = client.post(
        "/api/v1/auth/signup",
        json={"username": "testuser", "email": "test2@example.com", "password": "password123"}
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_login_and_token(client):
    # Signup first
    client.post(
        "/api/v1/auth/signup",
        json={"username": "testuser", "email": "test@example.com", "password": "password123"}
    )
    
    # Login
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "testuser", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_credentials(client):
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "nonexistent", "password": "wrongpassword"}
    )
    assert response.status_code == 401
