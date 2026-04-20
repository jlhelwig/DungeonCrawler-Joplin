import sqlite3

from fastapi.concurrency import run_in_threadpool

from game.engine.leveling import initial_stats
from game.models.character import CharacterCreate, CharacterOut
from game.repositories import audit, character as char_repo
from game.services.exceptions import BadRequestError, ForbiddenError, NotFoundError


async def create_character(
    db: sqlite3.Connection, user_id: str, data: CharacterCreate
) -> CharacterOut:
    def _create() -> CharacterOut:
        stats = initial_stats(data.char_class)
        char = char_repo.create_character(
            db,
            user_id=user_id,
            name=data.name,
            char_class=data.char_class,
            max_hp=stats["max_hp"],
            hp=stats["hp"],
            attack=stats["attack"],
            defense=stats["defense"],
        )
        audit.append(db, "character_created", user_id, char.id, {"name": char.name, "class": char.char_class})
        db.commit()
        return char

    return await run_in_threadpool(_create)


async def list_characters(db: sqlite3.Connection, user_id: str) -> list[CharacterOut]:
    return await run_in_threadpool(char_repo.list_for_user, db, user_id)


async def get_character(
    db: sqlite3.Connection, user_id: str, char_id: str
) -> CharacterOut:
    def _get() -> CharacterOut:
        char = char_repo.get_by_id(db, char_id)
        if char is None:
            raise NotFoundError("Character not found")
        if char.user_id != user_id:
            raise ForbiddenError()
        return char

    return await run_in_threadpool(_get)


async def delete_character(
    db: sqlite3.Connection, user_id: str, char_id: str
) -> None:
    def _delete() -> None:
        char = char_repo.get_by_id(db, char_id)
        if char is None:
            raise NotFoundError("Character not found")
        if char.user_id != user_id:
            raise ForbiddenError()
        char_repo.soft_delete(db, char_id)
        audit.append(db, "character_deleted", user_id, char_id, {"name": char.name})
        db.commit()

    await run_in_threadpool(_delete)
