import asyncio
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool
from sqlalchemy import select

from config import settings
from database import get_db
from middleware.auth_middleware import auth_middleware
from models import Song
from schemas import SongResponse
from util import prepare_audio_file, prepare_thumbnail_file, validate_upload, normalize_hex_code

router = APIRouter()

DB_TIMEOUT = settings.db_time_out
ALLOWED_AUDIO_TYPES = {"audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/aac", "audio/ogg"}
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.post("/upload", status_code=status.HTTP_201_CREATED, response_model=SongResponse)
async def upload_song(
    db: Annotated[AsyncSession, Depends(get_db)],
    user_dict: Annotated[dict, Depends(auth_middleware)],
    song: UploadFile = File(...),
    thumbnail: UploadFile = File(...),
    artist: str = Form(...),
    song_name: str = Form(...),
    hex_code: str = Form(...),
):
    artist = artist.strip()
    song_name = song_name.strip()
    normalized_hex_code = normalize_hex_code(hex_code)

    if not artist or not song_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="artist and song_name are required",
        )

    validate_upload(song, ALLOWED_AUDIO_TYPES, "audio")
    validate_upload(thumbnail, ALLOWED_IMAGE_TYPES, "thumbnail")

    song_id = str(uuid.uuid4())

    try:
        song.file.seek(0)
        thumbnail.file.seek(0)
        audio_url, thumbnail_url = await asyncio.gather(
            run_in_threadpool(prepare_audio_file, song.file, song_id),
            run_in_threadpool(prepare_thumbnail_file, thumbnail.file, song_id),
        )

        new_song = Song(
            id=song_id,
            song_url=audio_url,
            thumbnail_url=thumbnail_url,
            artist=artist,
            song_name=song_name,
            hex_code=normalized_hex_code,
            user_id=user_dict["uid"],
        )
        db.add(new_song)
        await asyncio.wait_for(db.commit(), timeout=DB_TIMEOUT)
        await db.refresh(new_song)

        return new_song
    except asyncio.TimeoutError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Database request timed out")
    except HTTPException:
        await db.rollback()
        raise
    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Song upload failed",
        ) from exc


@router.get("/allsongs", status_code=status.HTTP_200_OK, response_model=list[SongResponse])
async def get_all_songs(
    db: Annotated[AsyncSession, Depends(get_db)],
    _user_dict: Annotated[dict, Depends(auth_middleware)],
):
    try:
        result = await asyncio.wait_for(
            db.execute(select(Song).order_by(Song.song_name.asc())),
            timeout=DB_TIMEOUT,
        )
        return result.scalars().all()
    except asyncio.TimeoutError:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Database request timed out")
