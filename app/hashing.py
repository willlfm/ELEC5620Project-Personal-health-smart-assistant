from passlib.context import CryptContext
from passlib.hash import bcrypt
from typing import Optional
import bcrypt as bcrypt_lib

# Create password context with explicit bcrypt configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Hash:
    """Utility class for password hashing and verification using bcrypt."""
    
    @staticmethod
    def bcrypt(password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: The plain text password to hash
            
        Returns:
            str: The hashed password
        """
        # Use direct bcrypt to avoid passlib issues on Windows
        password_bytes = password[:72].encode('utf-8')
        salt = bcrypt_lib.gensalt()
        hashed = bcrypt_lib.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain password against its hash.
        
        Args:
            plain_password: The plain text password
            hashed_password: The hashed password to verify against
            
        Returns:
            bool: True if password matches, False otherwise
        """
        # Use direct bcrypt to avoid passlib issues on Windows
        password_bytes = plain_password[:72].encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt_lib.checkpw(password_bytes, hashed_bytes)

def create_access_token(data: dict, expires_delta: Optional["timedelta"] = None):
    """
    Create a JWT access token.
    
    Args:
        data: The data to encode in the token
        expires_delta: Optional expiration time
        
    Returns:
        str: The encoded JWT token
    """
    from datetime import datetime, timedelta
    from jose import JWTError, jwt
    import os
    
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, os.getenv("SECRET_KEY", "your-secret-key"), algorithm="HS256")
    return encoded_jwt
