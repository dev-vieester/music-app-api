from fastapi import FastAPI
from database import Base
from contextlib import asynccontextmanager
from database import engine
from routers import auth, song

@asynccontextmanager
async def lifespan(_app: FastAPI):
    #startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    #Shutdown
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

app.include_router(auth.router, tags=['Authentication'], prefix='/Auth')
app.include_router(song.router, tags=['Songs'], prefix='/Songs')


