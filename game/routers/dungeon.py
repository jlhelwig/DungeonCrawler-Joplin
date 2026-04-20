import sqlite3

from fastapi import APIRouter, Depends

from game.auth import get_current_user
from game.database import get_db
from game.models.dungeon import DungeonEnter, DungeonMoveResult, DungeonOut
from game.services import dungeon as dungeon_svc

router = APIRouter(prefix="/dungeons", tags=["dungeons"])


@router.post(
    "/",
    response_model=DungeonOut,
    status_code=201,
    summary="Enter the dungeon with a character",
)
async def enter_dungeon(
    data: DungeonEnter,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> DungeonOut:
    return await dungeon_svc.enter_dungeon(db, current_user["id"], data)


@router.get(
    "/{dungeon_id}",
    response_model=DungeonOut,
    summary="Get dungeon state",
)
async def get_dungeon(
    dungeon_id: str,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> DungeonOut:
    return await dungeon_svc.get_dungeon(db, current_user["id"], dungeon_id)


@router.post(
    "/{dungeon_id}/advance",
    response_model=DungeonMoveResult,
    summary="Advance to the next floor",
    responses={400: {"description": "Cannot advance (combat active or run complete)"}},
)
async def advance_floor(
    dungeon_id: str,
    current_user: sqlite3.Row = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> DungeonMoveResult:
    return await dungeon_svc.advance_floor(db, current_user["id"], dungeon_id)
