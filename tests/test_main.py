"""
Tests for the main FastAPI app (AI Health & Fitness Agent API).
"""
import pytest
from fastapi import status


def test_read_root(main_client):
    """Test the root endpoint."""
    response = main_client.get("/")
    assert response.status_code == status.HTTP_200_OK
    
    # The response might be HTML or JSON depending on static files
    if response.headers.get("content-type", "").startswith("application/json"):
        data = response.json()
        assert "message" in data or "endpoints" in data


def test_health_check(main_client):
    """Test the health check endpoint."""
    response = main_client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_diet_consultation(main_client):
    """Test the diet consultation endpoint."""
    query_data = {
        "query": "Give me a healthy breakfast recipe"
    }
    
    response = main_client.post("/api/diet", json=query_data)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert "response" in data
    assert "agent_type" in data
    assert data["agent_type"] == "diet"
    assert isinstance(data["response"], str)
    assert len(data["response"]) > 0


def test_diet_consultation_empty_query(main_client):
    """Test diet consultation with empty query."""
    query_data = {
        "query": ""
    }
    
    response = main_client.post("/api/diet", json=query_data)
    # Should still return 200 but might have a different response
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_422_UNPROCESSABLE_ENTITY]


def test_exercise_consultation(main_client):
    """Test the exercise consultation endpoint."""
    query_data = {
        "query": "Create a workout plan for me",
        "user_data": {
            "age": 28,
            "height_cm": 175,
            "weight_kg": 75,
            "fitness_level": "intermediate",
            "goal": "muscle gain"
        }
    }
    
    response = main_client.post("/api/exercise", json=query_data)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert "response" in data
    assert "agent_type" in data
    assert data["agent_type"] == "exercise"
    assert isinstance(data["response"], str)
    assert len(data["response"]) > 0


def test_exercise_consultation_without_user_data(main_client):
    """Test exercise consultation without user data."""
    query_data = {
        "query": "What exercises can I do at home?"
    }
    
    response = main_client.post("/api/exercise", json=query_data)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert "response" in data
    assert "agent_type" in data
    assert data["agent_type"] == "exercise"


def test_exercise_consultation_with_partial_user_data(main_client):
    """Test exercise consultation with partial user data."""
    query_data = {
        "query": "Recommend exercises for beginners",
        "user_data": {
            "fitness_level": "beginner"
        }
    }
    
    response = main_client.post("/api/exercise", json=query_data)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert "response" in data
    assert data["agent_type"] == "exercise"


def test_invalid_endpoint(main_client):
    """Test accessing an invalid endpoint."""
    response = main_client.get("/api/invalid")
    assert response.status_code == status.HTTP_404_NOT_FOUND

