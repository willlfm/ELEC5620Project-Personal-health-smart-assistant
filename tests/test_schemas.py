"""
Tests for Pydantic schemas.
"""
import pytest
from datetime import datetime
from pydantic import ValidationError
from app import schemas


def test_user_create_schema():
    """Test UserCreate schema validation."""
    user_data = {
        "user_id": "test_user_001",
        "username": "testuser",
        "email": "test@example.com",
        "password": "TestPassword123!"
    }
    
    user = schemas.UserCreate(**user_data)
    
    assert user.user_id == user_data["user_id"]
    assert user.username == user_data["username"]
    assert user.email == user_data["email"]
    assert user.password == user_data["password"]


def test_user_create_invalid_email():
    """Test UserCreate schema with invalid email."""
    user_data = {
        "user_id": "test_user_001",
        "username": "testuser",
        "email": "invalid-email",
        "password": "TestPassword123!"
    }
    
    with pytest.raises(ValidationError) as exc_info:
        schemas.UserCreate(**user_data)
    
    assert "email" in str(exc_info.value).lower()


def test_user_schema():
    """Test User schema."""
    user_data = {
        "id": 1,
        "user_id": "test_user_001",
        "username": "testuser",
        "email": "test@example.com",
        "registration_date": datetime.now()
    }
    
    user = schemas.User(**user_data)
    
    assert user.id == user_data["id"]
    assert user.user_id == user_data["user_id"]
    assert user.username == user_data["username"]
    assert user.email == user_data["email"]
    assert isinstance(user.registration_date, datetime)


def test_health_record_create_schema():
    """Test HealthRecordCreate schema."""
    record_data = {
        "user_id": 1,
        "record_type": "weight",
        "value": "75.5",
        "unit": "kg",
        "notes": "Morning weight"
    }
    
    record = schemas.HealthRecordCreate(**record_data)
    
    assert record.user_id == record_data["user_id"]
    assert record.record_type == record_data["record_type"]
    assert record.value == record_data["value"]
    assert record.unit == record_data["unit"]
    assert record.notes == record_data["notes"]


def test_health_record_create_minimal():
    """Test HealthRecordCreate with minimal required fields."""
    record_data = {
        "user_id": 1,
        "record_type": "exercise"
    }
    
    record = schemas.HealthRecordCreate(**record_data)
    
    assert record.user_id == record_data["user_id"]
    assert record.record_type == record_data["record_type"]
    assert record.value is None
    assert record.unit is None
    assert record.notes is None


def test_health_record_update_schema():
    """Test HealthRecordUpdate schema."""
    update_data = {
        "value": "76.0",
        "notes": "Evening weight"
    }
    
    record = schemas.HealthRecordUpdate(**update_data)
    
    assert record.value == update_data["value"]
    assert record.notes == update_data["notes"]
    assert record.record_type is None
    assert record.unit is None


def test_health_record_schema():
    """Test HealthRecord schema."""
    record_data = {
        "id": 1,
        "user_id": 1,
        "record_type": "weight",
        "value": "75.5",
        "unit": "kg",
        "notes": "Morning weight",
        "recorded_at": datetime.now(),
        "created_at": datetime.now()
    }
    
    record = schemas.HealthRecord(**record_data)
    
    assert record.id == record_data["id"]
    assert record.user_id == record_data["user_id"]
    assert record.record_type == record_data["record_type"]
    assert record.value == record_data["value"]
    assert record.unit == record_data["unit"]
    assert record.notes == record_data["notes"]
    assert isinstance(record.recorded_at, datetime)
    assert isinstance(record.created_at, datetime)


def test_token_schema():
    """Test Token schema."""
    token_data = {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer"
    }
    
    token = schemas.Token(**token_data)
    
    assert token.access_token == token_data["access_token"]
    assert token.token_type == token_data["token_type"]


def test_token_data_schema():
    """Test TokenData schema."""
    token_data = {
        "username": "testuser"
    }
    
    token = schemas.TokenData(**token_data)
    
    assert token.username == token_data["username"]


def test_token_data_optional():
    """Test TokenData schema with no username."""
    token = schemas.TokenData()
    
    assert token.username is None

