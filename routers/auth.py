from fastapi import APIRouter, Depends, HTTPException, status, Header
from schemas import CreateUser, CreateUserResponse, UseLogin, LoginToken
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from sqlalchemy import select
from models import Users
from middleware.auth_middleware import auth_middleware
import uuid
from util import hash_password, verify_password
from datetime import timedelta
from config import settings
from auth_util import create_access_token
import asyncio
router = APIRouter()

DB_TIMEOUT = settings.db_time_out

@router.post('/signup', response_model=CreateUserResponse, status_code=status.HTTP_201_CREATED)
async def sign_up(user: CreateUser, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        result = await asyncio.wait_for(db.execute(select(Users).where(Users.email == user.email)),timeout=DB_TIMEOUT)
        existing_email = result.scalars().first()

        if existing_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='User with email already exist')

        result = await asyncio.wait_for( db.execute(select(Users).where(Users.username == user.username)), timeout=DB_TIMEOUT)
        existing_username = result.scalars().first()

        if existing_username:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='User with username already exist')

        hashed_pw = hash_password(user.password)
        new_user = Users(user_id=str(uuid.uuid4()), username=user.username, hashed_password=hashed_pw, email=user.email)
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return new_user
    except asyncio.TimeoutError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Database request timed out"
        )

@router.post('/login', status_code=status.HTTP_200_OK, response_model=LoginToken)
async def login(user: UseLogin, db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        result = await asyncio.wait_for(db.execute(select(Users).where(Users.email == user.email)), timeout=DB_TIMEOUT)
        user_result = result.scalars().first()

        if not user_result or not verify_password(user.password, user_result.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(data={"sub": str(user_result.user_id)}, expires_delta=access_token_expires)
        res = LoginToken(user = user_result, token = access_token)
        return res
    except asyncio.TimeoutError:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Database request timed out")

@router.get("/me", status_code=status.HTTP_200_OK, response_model= CreateUserResponse)
async def get_current_user( db: Annotated[AsyncSession, Depends(get_db)], user_dict = Depends(auth_middleware)) :
    try:
        result = await asyncio.wait_for(db.execute(select(Users).where(Users.user_id == user_dict['uid'])), timeout=DB_TIMEOUT)
        user = result.scalars().first()

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return user
    except asyncio.TimeoutError:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Database request timed out")



