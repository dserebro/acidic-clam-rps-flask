from flask import Blueprint, jsonify, request

from . import service

api = Blueprint("api", __name__, url_prefix="/api")


@api.get("/games/<game_id>")
def get_game(game_id):
    game = service.get_game(game_id)
    if game is None:
        return jsonify({"error": "Game not found"}), 404
    return jsonify(game.to_dict())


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
