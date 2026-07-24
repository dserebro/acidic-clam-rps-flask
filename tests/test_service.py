import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

from app.service import create_game, get_game, make_move
from app.models import Game


@pytest.fixture
def temp_data_file(tmp_path):
    """Patch the DATA_FILE to a temp file for isolation."""
    data_file = tmp_path / "games.json"
    with patch("app.service.DATA_FILE", data_file):
        yield data_file


def test_create_game_returns_game(temp_data_file):
    game = create_game()
    assert isinstance(game, Game)
    assert game.id
    assert game.status == "waiting"
    assert game.player1_move is None
    assert game.player2_move is None
    assert game.winner is None
    assert game.created_at


def test_create_game_persists(temp_data_file):
    game = create_game()
    retrieved = get_game(game.id)
    assert retrieved is not None
    assert retrieved.id == game.id


def test_get_game_returns_none_for_missing(temp_data_file):
    result = get_game("nonexistent-id")
    assert result is None


def test_make_move_valid(temp_data_file):
    game = create_game()
    updated = make_move(game.id, 1, "rock")
    assert updated.player1_move == "rock"
    assert updated.status == "waiting"


def test_make_move_win_player1(temp_data_file):
    game = create_game()
    make_move(game.id, 1, "rock")
    final = make_move(game.id, 2, "scissors")
    assert final.status == "complete"
    assert final.winner == "player1"


def test_make_move_win_player2(temp_data_file):
    game = create_game()
    make_move(game.id, 1, "scissors")
    final = make_move(game.id, 2, "rock")
    assert final.status == "complete"
    assert final.winner == "player2"


def test_make_move_draw(temp_data_file):
    game = create_game()
    make_move(game.id, 1, "rock")
    final = make_move(game.id, 2, "rock")
    assert final.status == "complete"
    assert final.winner == "draw"


def test_make_move_invalid_player(temp_data_file):
    game = create_game()
    with pytest.raises(ValueError, match="Player must be 1 or 2"):
        make_move(game.id, 3, "rock")


def test_make_move_invalid_choice(temp_data_file):
    game = create_game()
    with pytest.raises(ValueError, match="Choice must be one of"):
        make_move(game.id, 1, "fire")


def test_make_move_duplicate_player1(temp_data_file):
    game = create_game()
    make_move(game.id, 1, "rock")
    with pytest.raises(ValueError, match="Player 1 has already moved"):
        make_move(game.id, 1, "paper")


def test_make_move_duplicate_player2(temp_data_file):
    game = create_game()
    make_move(game.id, 2, "rock")
    with pytest.raises(ValueError, match="Player 2 has already moved"):
        make_move(game.id, 2, "paper")


def test_make_move_game_not_found(temp_data_file):
    with pytest.raises(ValueError, match="Game not found"):
        make_move("nonexistent", 1, "rock")


def test_make_move_complete_game_raises(temp_data_file):
    game = create_game()
    make_move(game.id, 1, "rock")
    make_move(game.id, 2, "scissors")
    with pytest.raises(ValueError, match="Game is already complete"):
        make_move(game.id, 1, "paper")
