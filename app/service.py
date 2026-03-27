import json
import secrets
from datetime import datetime, timezone
from pathlib import Path

from .models import Game

DATA_FILE = Path(__file__).resolve().parent.parent / "var" / "data" / "games.json"

VALID_CHOICES = {"rock", "paper", "scissors"}

_BEATS = {
    "rock": {"scissors"},
    "scissors": {"paper"},
    "paper": {"rock"},
}


def _load_games() -> dict[str, dict]:
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return {}
    with open(DATA_FILE) as f:
        return json.load(f)


def _save_games(games: dict[str, dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(games, f, indent=2)


def create_game() -> Game:
    game = Game(
        id=secrets.token_hex(8),
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    games = _load_games()
    games[game.id] = game.to_dict()
    _save_games(games)
    return game


def get_game(game_id: str) -> Game | None:
    games = _load_games()
    data = games.get(game_id)
    if data is None:
        return None
    return Game.from_dict(data)


def make_move(game_id: str, player: int, choice: str) -> Game:
    if player not in (1, 2):
        raise ValueError("Player must be 1 or 2")
    if choice not in VALID_CHOICES:
        raise ValueError(f"Choice must be one of: {', '.join(sorted(VALID_CHOICES))}")

    games = _load_games()
    data = games.get(game_id)
    if data is None:
        raise ValueError("Game not found")

    game = Game.from_dict(data)

    if game.status == "complete":
        raise ValueError("Game is already complete")

    if player == 1:
        if game.player1_move is not None:
            raise ValueError("Player 1 has already moved")
        game.player1_move = choice
    else:
        if game.player2_move is not None:
            raise ValueError("Player 2 has already moved")
        game.player2_move = choice

    if game.player1_move and game.player2_move:
        game.status = "complete"
        if game.player1_move == game.player2_move:
            game.winner = "draw"
        elif game.player2_move in _BEATS[game.player1_move]:
            game.winner = "player1"
        else:
            game.winner = "player2"

    games[game.id] = game.to_dict()
    _save_games(games)
    return game
