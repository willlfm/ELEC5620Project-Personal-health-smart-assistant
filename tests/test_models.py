"""
Tests for database models.
"""
import pytest
from datetime import datetime
from app import models


def test_user_model_creation(test_db):
    """Test creating a User model instance."""
    user = models.User(
        user_id="test_user_001",
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    assert user.id is not None
    assert user.user_id == "test_user_001"
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert user.password_hash == "hashed_password"
    assert user.registration_date is not None
    assert isinstance(user.registration_date, datetime)


def test_user_unique_email(test_db):
    """Test that email must be unique."""
    user1 = models.User(
        user_id="test_user_001",
        username="testuser1",
        email="test@example.com",
        password_hash="hashed_password1"
    )
    
    user2 = models.User(
        user_id="test_user_002",
        username="testuser2",
        email="test@example.com",  # Same email
        password_hash="hashed_password2"
    )
    
    test_db.add(user1)
    test_db.commit()
    
    test_db.add(user2)
    with pytest.raises(Exception):  # Should raise IntegrityError
        test_db.commit()


def test_user_unique_user_id(test_db):
    """Test that user_id must be unique."""
    user1 = models.User(
        user_id="test_user_001",
        username="testuser1",
        email="test1@example.com",
        password_hash="hashed_password1"
    )
    
    user2 = models.User(
        user_id="test_user_001",  # Same user_id
        username="testuser2",
        email="test2@example.com",
        password_hash="hashed_password2"
    )
    
    test_db.add(user1)
    test_db.commit()
    
    test_db.add(user2)
    with pytest.raises(Exception):  # Should raise IntegrityError
        test_db.commit()


def test_health_record_model_creation(test_db):
    """Test creating a HealthRecord model instance."""
    # First create a user
    user = models.User(
        user_id="test_user_001",
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    # Create a health record
    health_record = models.HealthRecord(
        user_id=user.id,
        record_type="weight",
        value="75.5",
        unit="kg",
        notes="Morning weight"
    )
    
    test_db.add(health_record)
    test_db.commit()
    test_db.refresh(health_record)
    
    assert health_record.id is not None
    assert health_record.user_id == user.id
    assert health_record.record_type == "weight"
    assert health_record.value == "75.5"
    assert health_record.unit == "kg"
    assert health_record.notes == "Morning weight"
    assert health_record.recorded_at is not None
    assert health_record.created_at is not None


def test_health_record_with_minimal_data(test_db):
    """Test creating a health record with minimal required data."""
    user = models.User(
        user_id="test_user_001",
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    health_record = models.HealthRecord(
        user_id=user.id,
        record_type="exercise"
    )
    
    test_db.add(health_record)
    test_db.commit()
    test_db.refresh(health_record)
    
    assert health_record.id is not None
    assert health_record.user_id == user.id
    assert health_record.record_type == "exercise"
    assert health_record.value is None
    assert health_record.unit is None
    assert health_record.notes is None


def test_query_user_by_email(test_db):
    """Test querying user by email."""
    user = models.User(
        user_id="test_user_001",
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    test_db.add(user)
    test_db.commit()
    
    queried_user = test_db.query(models.User).filter(
        models.User.email == "test@example.com"
    ).first()
    
    assert queried_user is not None
    assert queried_user.email == "test@example.com"
    assert queried_user.username == "testuser"


def test_query_health_records_by_user(test_db):
    """Test querying health records by user_id."""
    user = models.User(
        user_id="test_user_001",
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    
    # Create multiple health records
    record1 = models.HealthRecord(user_id=user.id, record_type="weight", value="75")
    record2 = models.HealthRecord(user_id=user.id, record_type="height", value="175")
    
    test_db.add_all([record1, record2])
    test_db.commit()
    
    # Query all records for this user
    records = test_db.query(models.HealthRecord).filter(
        models.HealthRecord.user_id == user.id
    ).all()
    
    assert len(records) == 2
    assert records[0].user_id == user.id
    assert records[1].user_id == user.id

