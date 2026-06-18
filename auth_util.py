import jwt
from datetime import datetime, timedelta, UTC
from fastapi import Depends, HTTPException
from config import settings

def create_access_token(data: dict, expires_delta:timedelta | None = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({'exp': expire})
    encode_jwt = jwt.encode(to_encode, settings.secret_value, algorithm=settings.algorithm)
    return encode_jwt
