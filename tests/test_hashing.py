"""
Tests for the hashing utility module.
"""
import pytest
from app.hashing import Hash, create_access_token
from datetime import timedelta
from jose import jwt
import os


def test_bcrypt_hash():
    """Test password hashing."""
    password = "TestPassword123!"
    hashed = Hash.bcrypt(password)
    
    assert hashed is not None
    assert isinstance(hashed, str)
    assert hashed != password
    assert len(hashed) > 0


def test_bcrypt_hash_different_outputs():
    """Test that hashing the same password twice gives different results (due to salt)."""
    password = "TestPassword123!"
    hashed1 = Hash.bcrypt(password)
    hashed2 = Hash.bcrypt(password)
    
    # Hashes should be different due to different salts
    assert hashed1 != hashed2


def test_verify_correct_password():
    """Test password verification with correct password."""
    password = "TestPassword123!"
    hashed = Hash.bcrypt(password)
    
    result = Hash.verify(password, hashed)
    assert result is True


def test_verify_wrong_password():
    """Test password verification with wrong password."""
    password = "TestPassword123!"
    wrong_password = "WrongPassword123!"
    hashed = Hash.bcrypt(password)
    
    result = Hash.verify(wrong_password, hashed)
    assert result is False


def test_verify_empty_password():
    """Test password verification with empty password."""
    password = "TestPassword123!"
    hashed = Hash.bcrypt(password)
    
    result = Hash.verify("", hashed)
    assert result is False


def test_create_access_token():
    """Test JWT token creation."""
    data = {"sub": "123", "email": "test@example.com"}
    token = create_access_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_with_expiration():
    """Test JWT token creation with custom expiration."""
    data = {"sub": "123", "email": "test@example.com"}
    expires_delta = timedelta(minutes=30)
    token = create_access_token(data, expires_delta)
    
    assert token is not None
    assert isinstance(token, str)


def test_decode_access_token():
    """Test decoding JWT token."""
    data = {"sub": "123", "email": "test@example.com"}
    token = create_access_token(data)
    
    secret_key = os.getenv("SECRET_KEY", "your-secret-key")
    decoded = jwt.decode(token, secret_key, algorithms=["HS256"])
    
    assert decoded["sub"] == data["sub"]
    assert decoded["email"] == data["email"]
    assert "exp" in decoded


def test_token_contains_expiration():
    """Test that token contains expiration timestamp."""
    data = {"sub": "123"}
    token = create_access_token(data)
    
    secret_key = os.getenv("SECRET_KEY", "your-secret-key")
    decoded = jwt.decode(token, secret_key, algorithms=["HS256"])
    
    assert "exp" in decoded
    assert isinstance(decoded["exp"], int)

