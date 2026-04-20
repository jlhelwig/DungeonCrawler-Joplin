import sqlite3

from fastapi.concurrency import run_in_threadpool

from game.auth import create_access_token, hash_password, verify_password
from game.models.user import TokenResponse, UserCreate, UserOut
from game.repositories import audit, user as user_repo
from game.services.exceptions import BadRequestError, ConflictError, NotFoundError


async def register(db: sqlite3.Connection, data: UserCreate) -> UserOut:
    def _check_and_create() -> UserOut:
        if user_repo.username_exists(db, data.username):
            raise ConflictError("Username already taken")
        if user_repo.email_exists(db, data.email):
            raise ConflictError("Email already registered")
        hashed = hash_password(data.password)
        created = user_repo.create_user(db, data.username, data.email, hashed)
        db.commit()
        return created

    return await run_in_threadpool(_check_and_create)


async def login(db: sqlite3.Connection, username: str, password: str) -> TokenResponse:
    def _authenticate() -> TokenResponse:
        row = user_repo.get_by_username(db, username)
        if row is None or not verify_password(password, row["hashed_password"]):
            raise BadRequestError("Invalid username or password")
        return TokenResponse(access_token=create_access_token(row["id"]))

    return await run_in_threadpool(_authenticate)
