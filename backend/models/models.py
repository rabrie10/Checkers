from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime

# ==========================
# User model
# ==========================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)

    # Stats
    games_played = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    draws = Column(Integer, default=0)

    # Relationships (back_populates must match GameSession)
    games_as_player1 = relationship(
        "GameSession",
        back_populates="player1",
        foreign_keys="GameSession.player1_id"
    )
    games_as_player2 = relationship(
        "GameSession",
        back_populates="player2",
        foreign_keys="GameSession.player2_id"
    )

# ==========================
# Game session model
# ==========================
class GameSession(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, index=True)
    player1_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    player2_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    board_state = Column(String, default="initial_state")
    is_active = Column(Boolean, default=True)

    # Relationships
    player1 = relationship(
        "User",
        foreign_keys=[player1_id],
        back_populates="games_as_player1"
    )
    player2 = relationship(
        "User",
        foreign_keys=[player2_id],
        back_populates="games_as_player2"
    )
    moves = relationship("Move", back_populates="game_session")

# ==========================
# Move model
# ==========================
class Move(Base):
    __tablename__ = "moves"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("game_sessions.id"), nullable=False)
    player_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    from_square = Column(Integer)
    to_square = Column(Integer)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    game_session = relationship("GameSession", back_populates="moves")
    player = relationship("User")
