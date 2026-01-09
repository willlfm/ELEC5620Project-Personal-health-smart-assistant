"""
Pytest configuration and fixtures for testing.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import os
import sys

# Set test environment variables BEFORE any app imports
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key"

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import Base, get_db
from app import models


# In-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="function")
def test_db():
    """
    Create a fresh database for each test.
    """
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client_with_db(test_db):
    """
    Create a test client with overridden database dependency.
    """
    from app.main import app
    
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def main_client():
    """
    Create a test client for the main FastAPI app (AI Health & Fitness Agent).
    """
    # Mock the agents to avoid actual initialization
    import sys
    from unittest.mock import MagicMock
    
    # Mock agent modules
    sys.modules['agent.dietAgent'] = MagicMock()
    sys.modules['agent.exerciseAgent'] = MagicMock()
    
    # Create mock agents
    mock_diet_agent = MagicMock()
    mock_diet_agent.run.return_value = "This is a test diet response"
    
    mock_exercise_agent = MagicMock()
    mock_exercise_agent.run.return_value = "This is a test exercise response"
    
    sys.modules['agent.dietAgent'].get_agent = MagicMock(return_value=mock_diet_agent)
    sys.modules['agent.exerciseAgent'].get_exercise_agent = MagicMock(return_value=mock_exercise_agent)
    
    # Now import the main app
    from main import app
    
    with TestClient(app) as client:
        yield client


@pytest.fixture
def sample_user_data():
    """
    Sample user data for testing.
    """
    return {
        "user_id": "test_user_001",
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }


@pytest.fixture
def sample_health_record_data():
    """
    Sample health record data for testing.
    """
    return {
        "user_id": 1,
        "record_type": "weight",
        "value": "75.5",
        "unit": "kg",
        "notes": "Morning weight"
    }

