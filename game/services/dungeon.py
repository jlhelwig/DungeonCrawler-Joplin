import sqlite3

from fastapi.concurrency import run_in_threadpool

from game.models.dungeon import DungeonEnter, DungeonMoveResult, DungeonOut
from game.repositories import character as char_repo
from game.repositories import dungeon as dungeon_repo
from game.services.exceptions import BadRequestError, ForbiddenError, NotFoundError
from gamedata.config import MAX_DUNGEON_FLOOR


async def enter_dungeon(
    db: sqlite3.Connection, user_id: str, data: DungeonEnter
) -> DungeonOut:
    def _enter() -> DungeonOut:
        char = char_repo.get_by_id(db, data.character_id)
        if char is None:
            raise NotFoundError("Character not found")
        if char.user_id != user_id:
            raise ForbiddenError()
        if char.status == "dead":
            raise BadRequestError("Dead characters cannot enter the dungeon")
        existing = dungeon_repo.get_active_for_character(db, data.character_id)
        if existing:
            raise BadRequestError("Character already has an active dungeon run")
        dungeon = dungeon_repo.create_dungeon(db, data.character_id)
        db.commit()
        return dungeon

    return await run_in_threadpool(_enter)


async def get_dungeon(
    db: sqlite3.Connection, user_id: str, dungeon_id: str
) -> DungeonOut:
    def _get() -> DungeonOut:
        dungeon = dungeon_repo.get_by_id(db, dungeon_id)
        if dungeon is None:
            raise NotFoundError("Dungeon not found")
        char = char_repo.get_by_id(db, dungeon.character_id)
        if char is None or char.user_id != user_id:
            raise ForbiddenError()
        return dungeon

    return await run_in_threadpool(_get)


async def advance_floor(
    db: sqlite3.Connection, user_id: str, dungeon_id: str
) -> DungeonMoveResult:
    def _advance() -> DungeonMoveResult:
        dungeon = dungeon_repo.get_by_id(db, dungeon_id)
        if dungeon is None:
            raise NotFoundError("Dungeon not found")
        char = char_repo.get_by_id(db, dungeon.character_id)
        if char is None or char.user_id != user_id:
            raise ForbiddenError()
        if dungeon.state == "in_combat":
            raise BadRequestError("Resolve combat before moving")
        if dungeon.state in ("completed", "abandoned"):
            raise BadRequestError("This dungeon run is over")

        next_floor = dungeon.floor + 1
        if next_floor > MAX_DUNGEON_FLOOR:
            updated = dungeon_repo.update_state(db, dungeon_id, "completed")
            db.commit()
            return DungeonMoveResult(dungeon=updated, message="You have cleared the dungeon! Victory!")

        # 70% chance of encountering a monster on the next floor
        import random
        if random.random() < 0.70:
            from game.engine.monsters import random_monster_for_floor
            monster = random_monster_for_floor(next_floor)
            updated = dungeon_repo.update_state(db, dungeon_id, "in_combat", floor=next_floor)
            db.commit()
            return DungeonMoveResult(
                dungeon=updated,
                encounter=monster.id,
                message=f"Floor {next_floor}: A {monster.name} appears! Connect via WebSocket to fight.",
            )

        updated = dungeon_repo.update_state(db, dungeon_id, "exploring", floor=next_floor)
        db.commit()
        return DungeonMoveResult(dungeon=updated, message=f"Floor {next_floor}: The floor is clear.")

    return await run_in_threadpool(_advance)
