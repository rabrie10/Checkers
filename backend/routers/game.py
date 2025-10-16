from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import uuid

from services.security import get_current_user
from database import get_db
from models.models import User, GameSession
from services.game_logic import Board

router = APIRouter(prefix="/game", tags=["game"])
games = {}  # temporary in-memory store


# ---------- Profile ----------
@router.get("/profile")
def get_profile(user_id: str = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        return {"username": "Unknown", "wins": 0, "losses": 0, "draws": 0}
    return {"username": user.username, "wins": user.wins, "losses": user.losses, "draws": user.draws}


# ---------- Create Game ----------
class CreateGameResponse(BaseModel):
    game_id: str
    message: str

@router.post("/create_game", response_model=CreateGameResponse)
def create_game(user_id: str = Depends(get_current_user)):
    game_id = str(uuid.uuid4())
    games[game_id] = {
        "id": game_id,
        "player1_id": user_id,
        "player2_id": None,
        "board": Board(),
        "turn": user_id
    }
    return {"game_id": game_id, "message": "Game created"}


# ---------- Join Game ----------
class JoinRequest(BaseModel):
    player_name: str

@router.post("/join_game/{game_id}")
def join_game(game_id: str, request: JoinRequest, user_id: str = Depends(get_current_user)):
    if game_id not in games:
        return {"error": "Game not found"}
    if games[game_id]["player2_id"]:
        return {"error": "Game is full"}
    games[game_id]["player2_id"] = user_id
    return {"message": f"{request.player_name} joined the game {game_id}"}


# ---------- Make Move ----------
class MoveRequest(BaseModel):
    player_name: str
    from_square: int
    to_square: int

@router.post("/make_move/{game_id}")
def make_move(game_id: str, request: MoveRequest, user_id: str = Depends(get_current_user)):
    if game_id not in games:
        return {"error": "Game not found"}

    game = games[game_id]

    if game["turn"] != user_id:
        return {"error": "It's not your turn"}
    
    board: Board = game["board"]

    try:
        board.make_move([request.from_square, request.to_square])

        if user_id == game["player1_id"]:
            game["turn"] = game["player2_id"]
        else:
            game["turn"] = game["player1_id"]
        
        return {
            "message": f"{request.player_name} moved from {request.from_square} to {request.to_square}",
            "board": board.serialize_board(),
            "turn": game["turn"]
        }

    except ValueError as e:
        return {"error": str(e)}