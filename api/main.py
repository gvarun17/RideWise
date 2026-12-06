from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.config import get_settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    get_settings()  # fail fast at startup if a required setting is missing
    yield


app = FastAPI(
    title="Hyderabad Food Finder",
    lifespan=lifespan,
)


@app.get("/helloworld")
def hello_world() -> dict[str, str]:
    return {"status": "Hello World!"}


@app.get("/healthz")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
