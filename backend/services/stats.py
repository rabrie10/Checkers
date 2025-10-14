from sqlalchemy.orm import Session
from models.models import User


def update_user_stats(db: Session, winner_id: int | None, loser_id: int | None, draw: bool = False):
    if draw:

        for player_id in [winner_id, loser_id]:
            user = db.query(User).filter(User.id == player_id).first()
            if user:
                user.games_played += 1
                user.draws += 1
    
    else:

        winner = db.query(User).filter(User.id == winner_id).first()
        if winner:
            winner.games_played += 1
            winner.wins += 1

        loser = db.query(User).filter(User.id == loser_id).first()
        if loser:
            loser.games_played += 1
            loser.losses += 1
    
    db.commit()