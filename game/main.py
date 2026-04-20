"""
FastAPI application entry point.
Lifespan: initialises DB on startup.
Exception handlers: generic player-facing messages (Tier 1 A5).
"""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from game.database import init_db
from game.routers import auth, characters, dungeon
from game.settings import settings
from game.websocket.combat import combat_ws_endpoint

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting up — initialising database")
    init_db()
    yield
    logger.info("Shutting down")


limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="DungeonCrawler",
    version="0.1.0",
    description="Turn-based dungeon crawler — FastAPI + SQLite + WebSocket",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]

# CORS — explicit origins only, no wildcards (Tier 1 S2 / Tier 2 Security)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler — never expose stack traces (Tier 1 A5)
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception: %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# Routers
app.include_router(auth.router)
app.include_router(characters.router)
app.include_router(dungeon.router)


# WebSocket
@app.websocket("/ws/combat/{dungeon_id}")
async def ws_combat(websocket: WebSocket, dungeon_id: str) -> None:
    await combat_ws_endpoint(websocket, dungeon_id)


@app.get("/health", tags=["ops"], summary="Health check")
async def health() -> dict[str, str]:
    return {"status": "ok"}
