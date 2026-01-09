"""
Tests for the app/main.py FastAPI app (Health Assistant API with authentication).
"""
import pytest
from fastapi import status


def test_app_root(client_with_db):
    """Test the root endpoint of the app."""
    response = client_with_db.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "message" in data
    assert "Health Assistant API" in data["message"]


def test_app_health_check(client_with_db):
    """Test the health check endpoint of the app."""
    response = client_with_db.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_register_user(client_with_db, sample_user_data):
    """Test user registration."""
    response = client_with_db.post("/register", json=sample_user_data)
    assert response.status_code == status.HTTP_201_CREATED
    
    data = response.json()
    assert data["username"] == sample_user_data["username"]
    assert data["email"] == sample_user_data["email"]
    assert data["user_id"] == sample_user_data["user_id"]
    assert "id" in data
    assert "registration_date" in data
    assert "password" not in data  # Password should not be in response


def test_register_duplicate_email(client_with_db, sample_user_data):
    """Test registering with a duplicate email."""
    # First registration
    response1 = client_with_db.post("/register", json=sample_user_data)
    assert response1.status_code == status.HTTP_201_CREATED
    
    # Second registration with same email
    response2 = client_with_db.post("/register", json=sample_user_data)
    assert response2.status_code == status.HTTP_400_BAD_REQUEST
    assert "email already exists" in response2.json()["detail"].lower()


def test_register_invalid_email(client_with_db):
    """Test registration with invalid email format."""
    invalid_user_data = {
        "user_id": "test_user_002",
        "username": "testuser2",
        "email": "invalid-email",
        "password": "TestPassword123!"
    }
    
    response = client_with_db.post("/register", json=invalid_user_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_login_user(client_with_db, sample_user_data):
    """Test user login."""
    # First register the user
    register_response = client_with_db.post("/register", json=sample_user_data)
    assert register_response.status_code == status.HTTP_201_CREATED
    
    # Then login
    login_data = {
        "email": sample_user_data["email"],
        "password": sample_user_data["password"]
    }
    
    response = client_with_db.post("/login", data=login_data)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client_with_db, sample_user_data):
    """Test login with wrong password."""
    # Register the user
    client_with_db.post("/register", json=sample_user_data)
    
    # Try to login with wrong password
    login_data = {
        "email": sample_user_data["email"],
        "password": "WrongPassword123!"
    }
    
    response = client_with_db.post("/login", data=login_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_nonexistent_user(client_with_db):
    """Test login with non-existent user."""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "Password123!"
    }
    
    response = client_with_db.post("/login", data=login_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_current_user(client_with_db, sample_user_data):
    """Test getting current user info with valid token."""
    # Register and login
    client_with_db.post("/register", json=sample_user_data)
    
    login_data = {
        "email": sample_user_data["email"],
        "password": sample_user_data["password"]
    }
    login_response = client_with_db.post("/login", data=login_data)
    token = login_response.json()["access_token"]
    
    # Get current user with token
    headers = {"Authorization": f"Bearer {token}"}
    response = client_with_db.get("/me", headers=headers)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == sample_user_data["email"]
    assert data["username"] == sample_user_data["username"]


def test_get_current_user_invalid_token(client_with_db):
    """Test getting current user with invalid token."""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client_with_db.get("/me", headers=headers)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_current_user_no_token(client_with_db):
    """Test getting current user without token."""
    response = client_with_db.get("/me")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

