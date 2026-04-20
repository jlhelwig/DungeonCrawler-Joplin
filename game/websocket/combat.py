"""
WebSocket endpoint for real-time combat.
Delegates all game logic to the combat service — no business logic here.
Enforces: message size, rate limiting, Pydantic validation, auth at handshake.
"""
import logging
import sqlite3

from fastapi import WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from pydantic import ValidationError

from game.auth import _decode_token
from game.database import get_connection
from game.engine.monsters import random_monster_for_floor
from game.engine.combat import CharacterCombatStats
from game.models.combat import (
    CombatActionPayload,
    CombatStartPayload,
    WSIncomingMessage,
)
from game.repositories import character as char_repo, dungeon as dungeon_repo
from game.services import combat as combat_svc
from game.services.exceptions import BadRequestError, ForbiddenError, NotFoundError
from game.websocket.manager import manager
from gamedata.config import WS_MAX_MESSAGE_BYTES

logger = logging.getLogger(__name__)


async def _send_msg(session_id: str, msg_type: str, payload: dict) -> None:
    await manager.send(session_id, {"type": msg_type, "payload": payload})


async def _send_error(session_id: str, message: str) -> None:
    await _send_msg(session_id, "error", {"message": message, "code": "action_invalid"})


async def combat_ws_endpoint(websocket: WebSocket, dungeon_id: str) -> None:
    """
    WebSocket endpoint: /ws/combat/{dungeon_id}?token=<jwt>

    Auth at handshake — connection rejected if token invalid.
    """
    # Authenticate at handshake (Tier 2 Security)
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    try:
        user_id = _decode_token(token)
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return

    # Validate dungeon and character in DB before accepting the WS
    with get_connection() as db:
        dungeon = await run_in_threadpool(dungeon_repo.get_by_id, db, dungeon_id)
        if dungeon is None:
            await websocket.close(code=4004, reason="Dungeon not found")
            return

        char = await run_in_threadpool(char_repo.get_by_id, db, dungeon.character_id)
        if char is None or char.user_id != user_id:
            await websocket.close(code=4003, reason="Forbidden")
            return

        if dungeon.state != "in_combat":
            await websocket.close(code=4000, reason="No active combat on this dungeon")
            return

        # Spawn the monster for this floor (server-side)
        monster = await run_in_threadpool(random_monster_for_floor, dungeon.floor)
        char_stats = CharacterCombatStats(
            id=char.id,  # type: ignore[arg-type]
            name=char.name,
            level=char.level,
            hp=char.hp,
            max_hp=char.max_hp,
            attack=char.attack,
            defense=char.defense,
        )
        session = combat_svc.create_session(
            dungeon_id=dungeon_id,
            character_id=char.id,
            user_id=user_id,
            character=char_stats,
            monster=monster,
        )

    session_id = session.session_id
    await manager.connect(session_id, websocket)

    try:
        # Send combat_start
        start_payload = combat_svc.build_start_payload(session)
        start_dict = start_payload.model_dump()
        start_dict["floor"] = dungeon.floor
        await _send_msg(session_id, "combat_start", start_dict)

        while True:
            manager.touch(session_id)

            # Receive raw bytes and enforce max message size (Tier 1 S2)
            raw = await websocket.receive_text()
            if len(raw.encode()) > WS_MAX_MESSAGE_BYTES:
                await _send_error(session_id, "Message too large")
                continue

            # Per-client rate limiting (Tier 2)
            if not manager.check_rate_limit(session_id):
                await _send_error(session_id, "Rate limit exceeded")
                continue

            # Validate incoming message structure (Tier 2)
            try:
                msg = WSIncomingMessage.model_validate_json(raw)
            except ValidationError:
                await _send_error(session_id, "Malformed message")
                continue

            if msg.type != "combat_action":
                await _send_error(session_id, "Unknown message type")
                continue

            # Validate action payload
            try:
                action_payload = CombatActionPayload.model_validate(msg.payload)
            except ValidationError:
                await _send_error(session_id, "Invalid action payload")
                continue

            # Delegate to combat service — server is sole authority
            with get_connection() as db:
                try:
                    result, end = await run_in_threadpool(
                        combat_svc.process_action, session, action_payload.action, db
                    )
                except BadRequestError as exc:
                    await _send_error(session_id, str(exc.detail))
                    continue
                except Exception:
                    logger.exception("Combat error: session=%s", session_id)
                    await _send_error(session_id, "Internal server error")
                    continue

            if result is not None:
                await _send_msg(session_id, "combat_result", result.model_dump())

            if end is not None:
                await _send_msg(session_id, "combat_end", end.model_dump())
                break

    except WebSocketDisconnect:
        logger.info("WS client disconnected: session=%s", session_id)
        combat_svc.remove_session(session_id)
    except Exception:
        logger.exception("Unexpected WS error: session=%s", session_id)
    finally:
        await manager.disconnect(session_id)
