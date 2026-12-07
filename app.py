from flask import Flask, request, abort, render_template, redirect, url_for, jsonify
from datetime import datetime

from models import db, Game as GameRow, Rule
from games import GameLibrary, SAMPLE_GAMES

import random

app = Flask(__name__)
app.json.ensure_ascii = False  # show Icelandic letters properly

# --- Database setup (SQLite + Flask-SQLAlchemy) ---
# The database file is made in the instance/ folder (it is in .gitignore)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cardgames.db"
db.init_app(app)


def add_sample_games():
    """Copy the starting games from games.py into the database."""
    for game in SAMPLE_GAMES:
        row = GameRow(id=game.id, name=game.name, game_type="kortaspil",
                      min_players=game.min_players, max_players=game.max_players,
                      minutes=game.minutes, category=game.category)
        for number, text in enumerate(game.rules, start=1):
            row.rules.append(Rule(step_number=number, text=text))
        db.session.add(row)
    db.session.commit()


with app.app_context():
    db.create_all()  # makes the tables if they don't exist yet
    if GameRow.query.count() == 0:
        add_sample_games()


def get_library():
    """Load the games fresh from the database, so new games show up right away."""
    return GameLibrary.from_database()


def search_from_url(library):
    """Read the search and filters from the URL, e.g. ?q=kan&players=3&time=20&flokkur=Einspil"""
    text = request.args.get("q", "")
    players = request.args.get("players", type=int)
    max_minutes = request.args.get("time", type=int)
    category = request.args.get("flokkur")
    return library.search(text, players, max_minutes, category)


# --- Pages (HTML) ---
@app.route("/")
def index():
    # Home page: search bar and category cards
    return render_template("index.html", categories=get_library().categories())


@app.route("/leit")
def search():
    # Results page. Example: /leit?q=kan&players=3&time=20&flokkur=Fjölskylduspil
    # With nothing in the URL it shows all the games
    games = search_from_url(get_library())
    if request.args.get("blanda"):
        # The Shuffle button adds ?blanda=1, which puts the games in a random order
        random.shuffle(games)
    return render_template("leit.html", games=games)


@app.route("/spil/<int:game_id>")
def game_page(game_id):
    # Example: /spil/1 shows the game with id 1 and its rules
    found = get_library().get(game_id)
    if found is None:
        abort(404)
    return render_template("spil.html", game=found)


@app.route("/handahof")
def random_game():
    
    picked = get_library().random_game()
    return redirect(url_for("game_page", game_id=picked.id))


# --- JSON API (fyrir testing, eða ef einhver vantar raw data) ---
@app.route("/api/leit")
def api_search():
    # Same as /leit but returns JSON, e.g. /api/leit?flokkur=Einspil
    games = search_from_url(get_library())
    return jsonify([game.to_dict() for game in games])


@app.route("/api/flokkar")
def api_categories():
    # Lists alla catergories
    return jsonify(get_library().categories())


@app.route("/api/stats")
def stats():
    return jsonify({
        "total_games": GameRow.query.count(),
        "categories": len(set(g.category for g in GameRow.query.all())),
        "last_updated": datetime.utcnow().isoformat()
    })


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found", "message": "The requested resource does not exist"}), 404


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")