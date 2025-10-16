from fastapi import WebSocket, APIRouter, WebSocketDisconnect, Query
from typing import Dict, List
from services.game_logic import Board
from services.security import decode_access_token
from services.stats import update_user_stats
from database import SessionLocal

router = APIRouter(tags=["websocket"])

# Active player connections per game
active_connections: Dict[str, List[WebSocket]] = {}

# Game states per game_id
game_states: Dict[str, Board] = {}

# Map "Player1"/"Player2" to real user_ids
player_map: Dict[str, Dict[str, int]] = {}


@router.websocket("/{game_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    game_id: str,
    player_id: int = Query(None),
    token: str = Query(None),
):
    await websocket.accept()

    db = SessionLocal()

    # 🔐 Validate token
    if not token:
        await websocket.send_json({"error": "Missing token"})
        print("Missing token")
        await websocket.close(code=1008)
        db.close()
        return

    payload = decode_access_token(token)
    print("raw token", token)
    print("payload", payload)
    if not payload:
        await websocket.send_json({"error": "Invalid token"})
        print("Invalid token")
        await websocket.close(code=1008)
        db.close()
        return

    try:
        sub = int(payload.get("sub"))
    except (TypeError, ValueError):
        await websocket.send_json({"error": "Invalid token payload"})
        await websocket.close(code=1008)
        db.close()
        return

    if player_id is None or sub != player_id:
        await websocket.send_json({"error": "Player ID mismatch"})
        await websocket.close(code=1008)
        db.close()
        return

    # ✅ Passed auth → register player
    if game_id not in active_connections:
        active_connections[game_id] = []
        game_states[game_id] = Board()
        player_map[game_id] = {}

    active_connections[game_id].append(websocket)

    # Assign "Player1"/"Player2" based on join order
    if "Player1" not in player_map[game_id]:
        player_map[game_id]["Player1"] = sub
    elif "Player2" not in player_map[game_id]:
        player_map[game_id]["Player2"] = sub

    board = game_states[game_id]

    # 🎯 Send initial board state
    await websocket.send_json({
        "type": "game_update",
        "board": board.serialize_board(),
        "turn": board.turn,
        "player_map": player_map[game_id],
        "your_player": "Player1" if player_map[game_id].get("Player1") == sub else "Player2" if player_map[game_id].get("Player2") == sub else None
    })

    try:
        while True:
            data = await websocket.receive_json()
            action = data.get("action")

            if action == "move":
                from_square = data.get("from_square")
                to_square = data.get("to_square")

                # 🔒 Check if both players are present
                if len(player_map[game_id]) < 2:
                    await websocket.send_json({"error": "Waiting for second player to join"})
                    continue

                # 🔒 Check if it's this player's turn
                current_player = None
                if player_map[game_id].get("Player1") == sub:
                    current_player = "Player1"
                elif player_map[game_id].get("Player2") == sub:
                    current_player = "Player2"
                
                if current_player != board.turn:
                    await websocket.send_json({"error": "Not your turn"})
                    continue

                capture_moves, normal_moves = board.legal_moves()
                forced = board.forced_moves(capture_moves)

                print(f"Move attempt: {from_square} -> {to_square}")
                print(f"Capture moves: {capture_moves}")
                print(f"Normal moves: {normal_moves}")
                print(f"Forced moves: {forced}")

                # 🔎 Validate move
                if forced:
                    valid = any(
                        chain == [from_square, to_square]
                        or [from_square, to_square] == [chain[0], chain[-1]]
                        for chain in forced
                    )
                    if not valid:
                        await websocket.send_json({"error": "You must take a forced move"})
                        continue
                else:
                    # Check if it's a capture move (even if not forced for kings)
                    is_capture = any(
                        chain == [from_square, to_square]
                        or [from_square, to_square] == [chain[0], chain[-1]]
                        for chain in capture_moves
                    )
                    is_normal = [from_square, to_square] in normal_moves
                    
                    if not is_capture and not is_normal:
                        await websocket.send_json({"error": "Invalid move"})
                        continue

                # ✅ Apply move
                try:
                    board.make_move([from_square, to_square])
                except ValueError as e:
                    await websocket.send_json({"error": str(e)})
                    continue

                # 🔄 Broadcast update
                for conn in active_connections[game_id]:
                    update = {
                        "type": "game_update",
                        "board": board.serialize_board(),
                        "turn": board.turn,
                        "player_map": player_map[game_id]
                    }
                    await conn.send_json(update)

                # 🏆 Check winner
                result = board.check_result()
                if result:
                    if result in ["Player1", "Player2"]:
                        message = {"type": "game_over", "winner": result}
                        for conn in active_connections[game_id]:
                            await conn.send_json(message)
                        
                        winner_id = player_map[game_id][result]
                        loser_label = "Player2" if result == "Player1" else "Player1"
                        loser_id = player_map[game_id].get(loser_label)

                        if loser_id:
                            update_user_stats(db, winner_id, loser_id, draw=False)
                    elif result == "Draw":
                        message = {"type": "game_over", "winner": "Draw"}
                        for conn in active_connections[game_id]:
                            await conn.send_json(message)
                        p1 = player_map[game_id]["Player1"]
                        p2 = player_map[game_id]["Player2"]
                        if p1 and p2:
                            update_user_stats(db, p1, p2, draw=True)

                    break

    except WebSocketDisconnect:
        if websocket in active_connections.get(game_id, []):
            active_connections[game_id].remove(websocket)

        if not active_connections.get(game_id):
            active_connections.pop(game_id, None)
            game_states.pop(game_id, None)
            player_map.pop(game_id, None)

    except Exception as e:
        await websocket.send_json({"error": str(e)})

    finally:
        if websocket in active_connections.get(game_id, []):
            active_connections[game_id].remove(websocket)
        db.close()
