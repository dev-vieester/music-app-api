from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import URL
from config import settings

SQLALCHEMY_URL = URL.create(
    drivername=settings.drivername,
    username=settings.username,
    password=settings.password,
    host=settings.host,
    port=settings.port,
    database=settings.database,
)

connect_args = {}
if settings.drivername.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_async_engine(SQLALCHEMY_URL, connect_args=connect_args)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
