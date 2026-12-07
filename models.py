from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    game_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='waiting')
    # Added so the website can search and filter the games:
    min_players = db.Column(db.Integer, nullable=False, default=2)
    max_players = db.Column(db.Integer, nullable=False, default=4)
    minutes = db.Column(db.Integer, nullable=False, default=15)
    category = db.Column(db.String(50), nullable=False, default="Annað")
    difficulty = db.Column(db.Integer, nullable=False, default=1)  # 1 = easy, 2 = medium, 3 = hard
    min_age = db.Column(db.Integer, nullable=False, default=6)     # youngest age that can play
    rules = db.relationship("Rule", backref="game", order_by="Rule.step_number")
 
class Rule(db.Model):
    """One step in a game's rules, e.g. step 1: "Deal 7 cards to each player"."""
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey("game.id"), nullable=False)
    step_number = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)

from datetime import datetime

class Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=False)
    player_id = db.Column(db.Integer, db.ForeignKey('player.id'))
    card = db.Column(db.String(20))          # e.g. "AS", "KH", "10D"
    action = db.Column(db.String(50))        # e.g. "play", "draw", "discard"
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
 