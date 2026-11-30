from flask import Flask, jsonify, request, abort, render_template
from models import db, Game

app = Flask(__name__)
app.json.ensure_ascii = False

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cardgames.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return render_template("base.html")

@app.route("/api/games")
def get_games():
    games = Game.query.all()
    return jsonify([
        {
            "id": g.id,
            "name": g.name,
            "min_players": g.min_players,
            "max_players": g.max_players,
            "minutes": g.minutes,
            "category": g.category
        } for g in games
    ])

@app.route("/api/games/<int:game_id>")
def get_game(game_id):
    game = Game.query.get(game_id)
    if not game:
        abort(404)
    return jsonify({
        "id": game.id,
        "name": game.name,
        "min_players": game.min_players,
        "max_players": game.max_players,
        "minutes": game.minutes,
        "rules": game.rules,
        "category": game.category
    })

@app.route("/leit")
def search():
    text = request.args.get("q", "")
    query = Game.query
    if text:
        query = query.filter(Game.name.ilike(f"%{text}%"))
    games = query.all()
    return jsonify([
        {"id": g.id, "name": g.name, "category": g.category, "minutes": g.minutes}
        for g in games
    ])

@app.route("/api/add-dummy-data")
def add_dummy_data():
    games = [
        Game(name="Ólsen ólsen", min_players=2, max_players=6, minutes=15, category="Klassískt", rules="Útskýring á reglum..."),
        Game(name="Kani", min_players=2, max_players=4, minutes=10, category="Fljótt", rules="Útskýring á reglum..."),
        Game(name="Rommí", min_players=2, max_players=6, minutes=45, category="Klassískt", rules="Útskýring á reglum..."),
        Game(name="Kapall", min_players=1, max_players=1, minutes=10, category="Einfalt", rules="Útskýring á reglum..."),
    ]
    db.session.add_all(games)
    db.session.commit()
    return jsonify({"message": "Dummy data added"})

if __name__ == "__main__":
    app.run(debug=True)