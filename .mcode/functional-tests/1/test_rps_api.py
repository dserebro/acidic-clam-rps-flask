"""
Functional tests for the Rock Paper Scissors Flask API.

Endpoints under test:
  POST /api/games
  GET  /api/games/<game_id>
  POST /api/games/<game_id>/moves
"""

import requests
import pytest

BASE_URL = "http://127.0.0.1:5001"


@pytest.fixture(autouse=True)
def health_check():
    """Confirm the app is reachable before running tests."""
    resp = requests.post(f"{BASE_URL}/api/games", timeout=5)
    assert resp.status_code == 201, f"Health check failed: {resp.status_code}"


def create_game():
    """Helper: create a new game and return the JSON body."""
    resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
    assert resp.status_code == 201
    return resp.json()


def make_move(game_id, player, choice):
    """Helper: submit a move and return the response."""
    return requests.post(
        f"{BASE_URL}/api/games/{game_id}/moves",
        json={"player": player, "choice": choice},
        timeout=10,
    )


# ---------------------------------------------------------------------------
# POST /api/games
# ---------------------------------------------------------------------------

class TestCreateGame:
    """POST /api/games — happy path and initial state validation."""

    def test_create_game_returns_201(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        assert resp.status_code == 201

    def test_create_game_returns_json(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert isinstance(body, dict)

    def test_create_game_has_id(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert "id" in body
        assert isinstance(body["id"], str)
        assert len(body["id"]) > 0

    def test_create_game_initial_status_is_waiting(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert body["status"] == "waiting"

    def test_create_game_moves_are_null(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert body["player1_move"] is None
        assert body["player2_move"] is None

    def test_create_game_winner_is_null(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert body["winner"] is None

    def test_create_game_has_created_at(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        body = resp.json()
        assert "created_at" in body
        assert isinstance(body["created_at"], str)
        assert len(body["created_at"]) > 0

    def test_create_game_cors_header_present(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        # CORS header must be present (Flask-CORS is initialized on api Blueprint)
        assert "Access-Control-Allow-Origin" in resp.headers

    def test_create_game_content_type_json(self):
        resp = requests.post(f"{BASE_URL}/api/games", timeout=10)
        assert "application/json" in resp.headers.get("Content-Type", "")


# ---------------------------------------------------------------------------
# GET /api/games/<game_id>
# ---------------------------------------------------------------------------

class TestGetGame:
    """GET /api/games/<game_id> — retrieval of existing and nonexistent games."""

    def test_get_existing_game_returns_200(self):
        game = create_game()
        resp = requests.get(f"{BASE_URL}/api/games/{game['id']}", timeout=10)
        assert resp.status_code == 200

    def test_get_existing_game_returns_correct_data(self):
        game = create_game()
        resp = requests.get(f"{BASE_URL}/api/games/{game['id']}", timeout=10)
        body = resp.json()
        assert body["id"] == game["id"]
        assert body["status"] == "waiting"
        assert body["player1_move"] is None
        assert body["player2_move"] is None
        assert body["winner"] is None

    def test_get_nonexistent_game_returns_404(self):
        resp = requests.get(f"{BASE_URL}/api/games/nonexistent-game-id", timeout=10)
        assert resp.status_code == 404

    def test_get_nonexistent_game_returns_error_json(self):
        resp = requests.get(f"{BASE_URL}/api/games/nonexistent-game-id", timeout=10)
        body = resp.json()
        assert "error" in body
        assert body["error"] == "Game not found"

    def test_get_game_cors_header_present(self):
        game = create_game()
        resp = requests.get(f"{BASE_URL}/api/games/{game['id']}", timeout=10)
        assert "Access-Control-Allow-Origin" in resp.headers


# ---------------------------------------------------------------------------
# POST /api/games/<game_id>/moves — valid moves
# ---------------------------------------------------------------------------

class TestMakeMove:
    """POST /api/games/<game_id>/moves — valid player moves."""

    def test_player1_move_updates_game(self):
        game = create_game()
        resp = make_move(game["id"], 1, "rock")
        assert resp.status_code == 200
        body = resp.json()
        assert body["player1_move"] == "rock"
        assert body["player2_move"] is None
        assert body["status"] == "waiting"

    def test_player2_move_after_player1_completes_game(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        resp = make_move(game["id"], 2, "scissors")
        assert resp.status_code == 200
        body = resp.json()
        assert body["player1_move"] == "rock"
        assert body["player2_move"] == "scissors"
        assert body["status"] == "complete"

    def test_make_move_returns_json(self):
        game = create_game()
        resp = make_move(game["id"], 1, "paper")
        assert resp.status_code == 200
        body = resp.json()
        assert isinstance(body, dict)
        assert "id" in body

    def test_make_move_cors_header_present(self):
        game = create_game()
        resp = make_move(game["id"], 1, "scissors")
        assert "Access-Control-Allow-Origin" in resp.headers


# ---------------------------------------------------------------------------
# Game resolution logic
# ---------------------------------------------------------------------------

class TestGameResolution:
    """POST /api/games/<game_id>/moves — game outcome resolution."""

    def test_rock_beats_scissors_player1_wins(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        resp = make_move(game["id"], 2, "scissors")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "player1"

    def test_scissors_beats_paper_player2_wins(self):
        game = create_game()
        make_move(game["id"], 1, "paper")
        resp = make_move(game["id"], 2, "scissors")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "player2"

    def test_paper_beats_rock_player1_wins(self):
        game = create_game()
        make_move(game["id"], 1, "paper")
        resp = make_move(game["id"], 2, "rock")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "player1"

    def test_draw_same_choice_rock(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        resp = make_move(game["id"], 2, "rock")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "draw"

    def test_draw_same_choice_paper(self):
        game = create_game()
        make_move(game["id"], 1, "paper")
        resp = make_move(game["id"], 2, "paper")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "draw"

    def test_draw_same_choice_scissors(self):
        game = create_game()
        make_move(game["id"], 1, "scissors")
        resp = make_move(game["id"], 2, "scissors")
        body = resp.json()
        assert body["status"] == "complete"
        assert body["winner"] == "draw"


# ---------------------------------------------------------------------------
# POST /api/games/<game_id>/moves — error cases
# ---------------------------------------------------------------------------

class TestMakeMoveErrors:
    """POST /api/games/<game_id>/moves — validation and error responses."""

    def test_invalid_player_number_returns_422(self):
        game = create_game()
        resp = make_move(game["id"], 3, "rock")
        assert resp.status_code == 422

    def test_invalid_player_number_returns_error_json(self):
        game = create_game()
        resp = make_move(game["id"], 3, "rock")
        body = resp.json()
        assert "error" in body

    def test_invalid_choice_returns_422(self):
        game = create_game()
        resp = make_move(game["id"], 1, "invalid_choice")
        assert resp.status_code == 422

    def test_invalid_choice_returns_error_json(self):
        game = create_game()
        resp = make_move(game["id"], 1, "invalid_choice")
        body = resp.json()
        assert "error" in body

    def test_duplicate_player1_move_returns_422(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        resp = make_move(game["id"], 1, "paper")
        assert resp.status_code == 422

    def test_duplicate_player1_move_returns_error_json(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        resp = make_move(game["id"], 1, "paper")
        body = resp.json()
        assert "error" in body
        assert "already" in body["error"].lower() or "Player 1" in body["error"]

    def test_duplicate_player2_move_returns_422(self):
        game = create_game()
        make_move(game["id"], 2, "scissors")
        resp = make_move(game["id"], 2, "paper")
        assert resp.status_code == 422

    def test_move_on_completed_game_returns_422(self):
        game = create_game()
        make_move(game["id"], 1, "rock")
        make_move(game["id"], 2, "scissors")
        # Game is now complete, trying another move should fail
        resp = make_move(game["id"], 1, "paper")
        assert resp.status_code == 422

    def test_player_zero_returns_422(self):
        game = create_game()
        resp = make_move(game["id"], 0, "rock")
        assert resp.status_code == 422

    def test_invalid_choice_spock_returns_422(self):
        """'spock' is not a valid choice in this game."""
        game = create_game()
        resp = make_move(game["id"], 1, "spock")
        assert resp.status_code == 422

    def test_empty_choice_returns_422(self):
        game = create_game()
        resp = make_move(game["id"], 1, "")
        assert resp.status_code == 422
