import sqlite3

from fastapi import APIRouter, Depends

from game.database import get_db
from game.models.user import TokenResponse, UserCreate, UserOut
from game.services import auth as auth_svc

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=201,
    summary="Register a new user",
    responses={409: {"description": "Username or email already taken"}},
)
async def register(data: UserCreate, db: sqlite3.Connection = Depends(get_db)) -> UserOut:
    return await auth_svc.register(db, data)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in and receive a JWT",
    responses={400: {"description": "Invalid credentials"}},
)
async def login(data: UserCreate, db: sqlite3.Connection = Depends(get_db)) -> TokenResponse:
    return await auth_svc.login(db, data.username, data.password)
