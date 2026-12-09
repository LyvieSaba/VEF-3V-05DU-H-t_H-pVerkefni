from flask import Flask, request, abort, render_template, redirect, url_for, jsonify, session

from models import db, Game as GameRow, Rule
from games import GameLibrary, SAMPLE_GAMES

import random

app = Flask(__name__)
app.json.ensure_ascii = False  # show Icelandic letters properly
app.secret_key = "spilasida-skolaverkefni"

# --- Database setup (SQLite + Flask-SQLAlchemy) ---
# The database file is made in the instance/ folder (it is in .gitignore)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cardgames.db"
db.init_app(app)


def add_sample_games():
    """Copy the starting games from games.py into the database."""
    for game in SAMPLE_GAMES:
        row = GameRow(id=game.id, name=game.name, game_type="kortaspil",
                      min_players=game.min_players, max_players=game.max_players,
                      minutes=game.minutes, category=game.category,
                      difficulty=game.difficulty, min_age=game.min_age)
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
    """Read the search and filters from the URL and return the matching games.
    Example: /leit?q=kan&players=3&min_time=10&time=30&flokkur=Einspil&erfidleiki=1&aldur=8&rada=stutt
    Empty boxes in the form are ignored."""
    return library.search(
        text=request.args.get("q", ""),
        players=request.args.get("players", type=int),           # number of players
        min_minutes=request.args.get("min_time", type=int),      # playtime from
        max_minutes=request.args.get("time", type=int),          # playtime to
        category=request.args.get("flokkur"),                    # category name
        difficulty=request.args.get("erfidleiki", type=int),     # 1 easy, 2 medium, 3 hard
        age=request.args.get("aldur", type=int),                 # age of the youngest player
        sort_by=request.args.get("rada"),                        # nafn, stutt, langt, audvelt
    )


# --- Language (English / Icelandic) ---
@app.context_processor
def add_language():
    # Gives every template lang ("en" or "is") and t(english, icelandic),
    # which picks the text in the language the user chose. English is the default.
    lang = session.get("lang", "en")

    def t(english, icelandic):
        return english if lang == "en" else icelandic

    return {"t": t, "lang": lang}


@app.route("/tungumal")
def switch_language():
    # The language button: flips English <-> Icelandic and goes back to the same page
    session["lang"] = "is" if session.get("lang", "en") == "en" else "en"
    return redirect(request.referrer or url_for("index"))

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

    # If the game came from Random, the URL has ?nr=... (its place in the list of rolled games)
    rolled = session.get("rolled", [])
    nr = request.args.get("nr", type=int)
    if nr is None or not (0 <= nr < len(rolled)) or rolled[nr] != game_id:
        nr = None  # not from Random, so no Previous/Next buttons

    return render_template("spil.html", game=found, nr=nr, rolled=rolled)


@app.route("/handahof")
def random_game():
    # Picks a random game, remembers it, and sends the user to its page
    rolled = session.get("rolled", [])
    last_id = rolled[-1] if rolled else None
    picked = get_library().random_game(not_id=last_id)

    rolled.append(picked.id)
    session["rolled"] = rolled[-20:]  # remember the last 20 rolls
    nr = len(session["rolled"]) - 1
    return redirect(url_for("game_page", game_id=picked.id, nr=nr))

# --- Error pages ---
@app.errorhandler(404)
def page_not_found(error):
    # Shown for every page or game that doesn't exist, e.g. /spil/999
    return render_template("404.html"), 404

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
    app.run(debug=True)
 
