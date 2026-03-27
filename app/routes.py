from flask import Blueprint, jsonify, render_template, request

from . import service

pages = Blueprint("pages", __name__)
api = Blueprint("api", __name__, url_prefix="/api")


# ---------- Pages ----------

@pages.route("/")
def index():
    return render_template("index.html")


@pages.route("/games/<game_id>")
def game_page(game_id):
    game = service.get_game(game_id)
    if game is None:
        return "Game not found", 404
    return render_template("game.html", game=game)


# ---------- API ----------

@api.post("/games")
def create_game():
    game = service.create_game()
    return jsonify(game.to_dict()), 201


@api.post("/games/<game_id>/moves")
def make_move(game_id):
    body = request.get_json()
    try:
        game = service.make_move(game_id, body["player"], body["choice"])
    except ValueError as e:
        return jsonify({"error": str(e)}), 422
    return jsonify(game.to_dict())
