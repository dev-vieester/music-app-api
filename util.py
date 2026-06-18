from typing import BinaryIO
from pwdlib import PasswordHash
import cloudinary
import cloudinary.uploader
from config import settings
import uuid
from fastapi import UploadFile, status, HTTPException

password_hash = PasswordHash.recommended()

def hash_password(password: str):
    return password_hash.hash(password)

def verify_password(password: str, hashed_password):
    return password_hash.verify(password, hashed_password)

cloudinary.config(
    cloud_name = settings.cloud_name,
    api_key = settings.api_key,
    api_secret = settings.api_secret,
    secure=settings.secure
)

def prepare_audio_file(audio_file: BinaryIO, song_id: str | None = None) -> str:
    song_id = song_id or str(uuid.uuid4())
    audio_res = cloudinary.uploader.upload(file=audio_file,  resource_type='video', folder=f'songs/{song_id}')
    return audio_res.get('secure_url') or audio_res['url']

def prepare_thumbnail_file(thumbnail_file: BinaryIO, song_id: str | None = None) -> str:
    song_id = song_id or str(uuid.uuid4())
    thumbnail_file_res = cloudinary.uploader.upload(file=thumbnail_file,  resource_type='image', folder=f'songs/{song_id}')
    return thumbnail_file_res.get('secure_url') or thumbnail_file_res['url']

def validate_upload(file: UploadFile, allowed_types: set[str], label: str) -> None:
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {label} file type",
        )


def normalize_hex_code(hex_code: str) -> str:
    normalized = hex_code.strip().removeprefix("#")
    if len(normalized) != 6 or any(char not in "0123456789abcdefABCDEF" for char in normalized):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="hex_code must be a valid 6-character hex color",
        )
    return normalized.upper()