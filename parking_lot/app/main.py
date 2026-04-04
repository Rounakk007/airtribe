from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.router import router
from app.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup (use Alembic for production migrations)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Smart Parking Lot API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)
