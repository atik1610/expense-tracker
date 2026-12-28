"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app import models  # noqa: F401 - ensure model metadata is registered
from app.routers import auth, transactions


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Creates tables automatically for a fresh deployment. For larger systems,
    # replace create_all with a migration tool such as Alembic.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Personal Expense Tracker API",
    description="JWT-authenticated income and expense tracking with per-user ownership.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(transactions.router)


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    return {"message": "Expense Tracker API is running", "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
