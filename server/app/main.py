from contextlib import asynccontextmanager

from app.db.models import User
from app.db.session import Base, engine
from fastapi import FastAPI

from app.routers.auth_router import auth_router
from app.routers.user_router import user_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

app.include_router(router=auth_router, prefix="/auth", tags=["auth"])
app.include_router(router=user_router, prefix="/user", tags=["user"])