from flask import Flask, jsonify, request, abort, render_template
from models import db, Player, Game, GamePlayer, Move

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
        {"id": g.id, "name": g.name, "game_type": g.game_type, "status": g.status}
        for g in games
    ])

@app.route("/api/games/<int:game_id>")
def get_game(game_id):
    game = Game.query.get(game_id)
    if not game:
        abort(404)
    return jsonify({
        "id": game.id,
        "name": game.name,
        "game_type": game.game_type,
        "status": game.status
    })

@app.route("/api/create-game", methods=["POST"])
def create_game():
    data = request.get_json() or {}
    game = Game(
        name=data.get("name", "Nýr leikur"),
        game_type=data.get("game_type", "poker")
    )
    db.session.add(game)
    db.session.commit()
    return jsonify({"message": "Leikur búinn til", "id": game.id})

@app.route("/api/join-game", methods=["POST"])
def join_game():
    data = request.get_json() or {}
    gp = GamePlayer(
        game_id=data.get("game_id"),
        player_id=data.get("player_id"),
        seat=data.get("seat", 1),
        chips=1000
    )
    db.session.add(gp)
    db.session.commit()
    return jsonify({"message": "Leikmaður bætt við leik"})

@app.route("/api/start-game/<int:game_id>", methods=["POST"])
def start_game(game_id):
    game = Game.query.get(game_id)
    if not game:
        abort(404)
    game.status = "active"
    db.session.commit()
    return jsonify({"message": "Leikur hafinn", "status": game.status})

@app.route("/api/add-move", methods=["POST"])
def add_move():
    data = request.get_json() or {}
    move = Move(
        game_id=data.get("game_id"),
        player_id=data.get("player_id"),
        card=data.get("card"),
        action=data.get("action", "play")
    )
    db.session.add(move)
    db.session.commit()
    return jsonify({"message": "Hreyfing skráð", "card": move.card})

@app.route("/api/game/<int:game_id>/players")
def get_game_players(game_id):
    players = GamePlayer.query.filter_by(game_id=game_id).all()
    return jsonify([
        {"player_id": p.player_id, "seat": p.seat, "chips": p.chips}
        for p in players
    ])

@app.route("/api/add-dummy-data")
def add_dummy_data():
    p1 = Player(username="alice", email="alice@example.com")
    p2 = Player(username="bob", email="bob@example.com")
    g1 = Game(name="Poker Night", game_type="poker")
    g2 = Game(name="Rommí", game_type="rummy")
    db.session.add_all([p1, p2, g1, g2])
    db.session.commit()
    return jsonify({"message": "Dummy data added"})

@app.route("/leit")
def search():
    text = request.args.get("q", "")
    query = Game.query
    if text:
        query = query.filter(Game.name.ilike(f"%{text}%"))
    games = query.all()
    return jsonify([
        {"id": g.id, "name": g.name, "game_type": g.game_type, "status": g.status}
        for g in games
    ])

if __name__ == "__main__":
    app.run(debug=True)