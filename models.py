from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    min_players = db.Column(db.Integer)
    max_players = db.Column(db.Integer)
    minutes = db.Column(db.Integer)
    rules = db.Column(db.Text)
    category = db.Column(db.String(50))