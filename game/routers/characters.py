import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends

from game.auth import get_current_user
from game.database import get_db
from game.models.character import CharacterCreate, CharacterDelete, CharacterOut
from game.services import character as char_svc

router = APIRouter(prefix="/characters", tags=["characters"])


@router.post(
    "/",
    response_model=CharacterOut,
    status_code=201,
    summary="Create a new character",
)
async def create_character(
    data: CharacterCreate,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> CharacterOut:
    return await char_svc.create_character(db, current_user["id"], data)


@router.get(
    "/",
    response_model=list[CharacterOut],
    summary="List my characters",
)
async def list_characters(
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> list[CharacterOut]:
    return await char_svc.list_characters(db, current_user["id"])


@router.get(
    "/{char_id}",
    response_model=CharacterOut,
    summary="Get a character by ID",
    responses={404: {"description": "Not found"}, 403: {"description": "Forbidden"}},
)
async def get_character(
    char_id: str,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> CharacterOut:
    return await char_svc.get_character(db, current_user["id"], char_id)


@router.delete(
    "/{char_id}",
    status_code=204,
    summary="Delete a character (requires confirm_delete=true)",
    responses={400: {"description": "Confirmation required"}},
)
async def delete_character(
    char_id: str,
    body: CharacterDelete,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> None:
    if not body.confirm_delete:
        from game.services.exceptions import BadRequestError
        raise BadRequestError("Must set confirm_delete=true to delete a character")
    await char_svc.delete_character(db, current_user["id"], char_id)
