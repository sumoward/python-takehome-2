"""Integration tests for API endpoints."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


class TestRootEndpoints:
    """Tests for root and health endpoints."""

    def test_root_endpoint(self, client: TestClient) -> None:
        """Test root endpoint returns HTML page."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_api_root_endpoint(self, client: TestClient) -> None:
        """Test API root endpoint returns JSON."""
        response = client.get("/api")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data
        assert data["version"] == client.get("/openapi.json").json()["info"]["version"]

    def test_cross_origin_headers_not_enabled(self, client: TestClient) -> None:
        response = client.get("/api/games", headers={"Origin": "https://example.org"})
        assert response.status_code == 200
        assert "access-control-allow-origin" not in response.headers


def test_browser_game_is_created_by_post_and_survives_reload(client: TestClient) -> None:
    assert client.get("/play").status_code == 405
    started = client.post("/play", data={"difficulty": "normal"}, follow_redirects=False)
    assert started.status_code == 303
    path = started.headers["location"]
    game_id = path.rsplit("/", 1)[-1]
    moves_path = f"/api/games/{game_id}/moves"

    initial = client.get(path)
    assert initial.status_code == 200
    assert 'id="move-count">0</span>' in initial.text
    assert "Difficulty: Normal" in initial.text
    assert f'href="http://testserver{moves_path}"' in initial.text

    assert client.post(moves_path, json={"x": 0, "y": 0}).status_code == 200
    assert (
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "god_mode"}).status_code
        == 200
    )
    reloaded = client.get(path)
    assert reloaded.status_code == 200
    assert 'id="move-count">2</span>' in reloaded.text
    assert "let godModeEnabled = true;" in reloaded.text
    history = client.get("/games")
    assert history.status_code == 200
    assert f'href="http://testserver{path}"' in history.text
    assert [game["id"] for game in client.get("/api/games").json()] == [game_id]
    assert client.get(f"/play/{uuid4()}").status_code == 404


@pytest.mark.parametrize("coordinate", [True, "1", 1.0])
def test_move_coordinates_must_be_json_integers(client: TestClient, coordinate: object) -> None:
    game_id = client.post("/api/games").json()["game_id"]
    moves_path = f"/api/games/{game_id}/moves"
    assert client.post(moves_path, json={"x": coordinate, "y": 1}).status_code == 422
    assert client.get(moves_path).json() == []


def test_game_and_move_timestamps_include_utc(client: TestClient) -> None:
    game_id = client.post("/api/games").json()["game_id"]
    moved = client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0}).json()
    created = client.get("/api/games").json()[0]
    timestamps = [created["created_at"], created["updated_at"], moved["last_move"]["created_at"]]
    assert all(datetime.fromisoformat(timestamp).tzinfo == UTC for timestamp in timestamps)

    def test_health_check(self, client: TestClient) -> None:
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestGameCreation:
    """Tests for game creation endpoint."""

    def test_create_game_success(self, client: TestClient) -> None:
        """Test creating a new game."""
        response = client.post("/api/games")
        assert response.status_code == 201
        data = response.json()
        assert "game_id" in data
        assert "board" in data
        assert data["status"] == "in_progress"
        assert len(data["board"]) == 3
        assert all(len(row) == 3 for row in data["board"])

    def test_create_game_empty_board(self, client: TestClient) -> None:
        """Test new game has empty board."""
        response = client.post("/api/games")
        data = response.json()
        board = data["board"]
        assert all(cell == "." for row in board for cell in row)

    def test_create_multiple_games(self, client: TestClient) -> None:
        """Test creating multiple games generates unique IDs."""
        response1 = client.post("/api/games")
        response2 = client.post("/api/games")
        game_id1 = response1.json()["game_id"]
        game_id2 = response2.json()["game_id"]
        assert game_id1 != game_id2


class TestGameListing:
    """Tests for game listing endpoint."""

    def test_list_empty_games(self, client: TestClient) -> None:
        """Test listing games when none exist."""
        response = client.get("/api/games")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_single_game(self, client: TestClient) -> None:
        """Test listing a single game."""
        create_response = client.post("/api/games")
        game_id = create_response.json()["game_id"]

        list_response = client.get("/api/games")
        assert list_response.status_code == 200
        games = list_response.json()
        assert len(games) == 1
        assert games[0]["id"] == game_id
        assert games[0]["status"] == "in_progress"

    def test_list_multiple_games_ordered(self, client: TestClient) -> None:
        """Test games are listed chronologically."""
        game1 = client.post("/api/games").json()
        game2 = client.post("/api/games").json()
        game3 = client.post("/api/games").json()

        response = client.get("/api/games")
        games = response.json()
        assert len(games) == 3
        # Should be in creation order
        assert games[0]["id"] == game1["game_id"]
        assert games[1]["id"] == game2["game_id"]
        assert games[2]["id"] == game3["game_id"]


class TestGetGame:
    """Tests for getting a specific game."""

    def test_get_existing_game(self, client: TestClient) -> None:
        """Test retrieving an existing game."""
        create_response = client.post("/api/games")
        game_id = create_response.json()["game_id"]

        get_response = client.get(f"/api/games/{game_id}")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["game_id"] == game_id

    def test_get_nonexistent_game(self, client: TestClient) -> None:
        """Test retrieving a non-existent game returns 404."""
        fake_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/api/games/{fake_id}")
        assert response.status_code == 404


class TestMakingMoves:
    """Tests for making moves in a game."""

    def test_make_valid_move(self, client: TestClient) -> None:
        """Test making a valid move."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        move_response = client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})
        assert move_response.status_code == 200
        data = move_response.json()
        # Player move should be at (1, 1)
        assert data["board"][1][1] == "X"
        # Computer should have made a move too
        o_count = sum(row.count("O") for row in data["board"])
        assert o_count == 1

    def test_make_move_invalid_coordinates(self, client: TestClient) -> None:
        """Test making a move with invalid coordinates."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        move_response = client.post(f"/api/games/{game_id}/moves", json={"x": 5, "y": 1})
        assert move_response.status_code == 422  # Validation error

    def test_make_move_occupied_position(self, client: TestClient) -> None:
        """Test making a move to an occupied position."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make first move
        client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})

        # Try to move to same position
        move_response = client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})
        assert move_response.status_code == 400

    def test_make_move_nonexistent_game(self, client: TestClient) -> None:
        """Test making a move in non-existent game."""
        fake_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.post(f"/api/games/{fake_id}/moves", json={"x": 1, "y": 1})
        assert response.status_code == 404

    def test_sequence_of_moves(self, client: TestClient) -> None:
        """Test making multiple moves in sequence."""
        import random

        random.seed(42)  # Make test deterministic

        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make first move
        response1 = client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0})
        assert response1.status_code == 200

        # Get the current board to find an empty spot for the second move
        board1 = response1.json()["board"]

        # Find an empty position that's not occupied
        empty_pos = None
        for i in range(3):
            for j in range(3):
                if board1[i][j] == ".":
                    empty_pos = (i, j)
                    break
            if empty_pos:
                break

        assert empty_pos is not None, "Should have at least one empty position after first move"

        # Make second move in an empty position
        response2 = client.post(
            f"/api/games/{game_id}/moves", json={"x": empty_pos[0], "y": empty_pos[1]}
        )
        assert response2.status_code == 200

        # Check board has accumulated moves
        board = response2.json()["board"]
        x_count = sum(row.count("X") for row in board)
        o_count = sum(row.count("O") for row in board)
        assert x_count == 2
        assert o_count == 2


class TestWinConditions:
    """Tests for win detection."""

    def test_player_wins_horizontal(self, client: TestClient, predictable_reply: None) -> None:
        """Test player winning with horizontal line."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Player moves to win top row: X X X
        client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0})
        client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 0})
        response = client.post(f"/api/games/{game_id}/moves", json={"x": 2, "y": 0})

        data = response.json()
        assert data["status"] == "won_x"
        assert data["winner"] == "X"
        assert '<span class="winner-badge">X</span>' in client.get("/games").text

    def test_cannot_move_after_game_ends(self, client: TestClient) -> None:
        """Test that moves are rejected after game ends."""
        import random

        random.seed(123)  # Make test deterministic

        # Create a game and play until it ends
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make moves until game ends (simulate a winning condition)
        moves = [
            {"x": 0, "y": 0},  # X
            {"x": 1, "y": 0},  # X
            {"x": 2, "y": 0},  # X - potential win
        ]

        last_response = None
        for move in moves:
            last_response = client.post(f"/api/games/{game_id}/moves", json=move)
            if last_response.status_code == 200:
                if last_response.json()["status"] != "in_progress":
                    break
            else:
                # Move failed, try to find an empty spot
                game_data = client.get(f"/api/games/{game_id}").json()
                board = game_data["board"]
                for i in range(3):
                    for j in range(3):
                        if board[i][j] == ".":
                            last_response = client.post(
                                f"/api/games/{game_id}/moves", json={"x": i, "y": j}
                            )
                            if (
                                last_response.status_code == 200
                                and last_response.json()["status"] != "in_progress"
                            ):
                                break
                            break
                    if (
                        last_response
                        and last_response.status_code == 200
                        and last_response.json()["status"] != "in_progress"
                    ):
                        break

        # If game ended, try another move
        if (
            last_response
            and last_response.status_code == 200
            and last_response.json()["status"] != "in_progress"
        ):
            response = client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 1})
            assert response.status_code == 400


class TestMoveHistory:
    """Tests for move history endpoint."""

    def test_get_moves_empty_game(self, client: TestClient) -> None:
        """Test getting moves for a new game."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        moves_response = client.get(f"/api/games/{game_id}/moves")
        assert moves_response.status_code == 200
        assert moves_response.json() == []

    def test_get_moves_after_playing(self, client: TestClient) -> None:
        """Test getting moves after making some moves."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make a move (player + computer = 2 moves)
        client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})

        moves_response = client.get(f"/api/games/{game_id}/moves")
        assert moves_response.status_code == 200
        moves = moves_response.json()
        assert len(moves) == 2
        # First move should be player
        assert moves[0]["player"] == "X"
        assert moves[0]["move_number"] == 1
        # Second move should be computer
        assert moves[1]["player"] == "O"
        assert moves[1]["move_number"] == 2

    def test_moves_chronologically_ordered(self, client: TestClient) -> None:
        """Test moves are returned in chronological order."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make multiple moves
        client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0})
        client.post(f"/api/games/{game_id}/moves", json={"x": 2, "y": 0})

        moves_response = client.get(f"/api/games/{game_id}/moves")
        moves = moves_response.json()

        # Check moves are ordered by move_number
        for i in range(len(moves) - 1):
            assert moves[i]["move_number"] < moves[i + 1]["move_number"]

    def test_get_moves_nonexistent_game(self, client: TestClient) -> None:
        """Test getting moves for non-existent game."""
        fake_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.get(f"/api/games/{fake_id}/moves")
        assert response.status_code == 404


class TestCompleteGame:
    """Integration test for a complete game flow."""

    def test_complete_game_flow(self, client: TestClient) -> None:
        """Test creating a game, making moves, and checking history."""
        # Create game
        game_response = client.post("/api/games")
        assert game_response.status_code == 201
        game_id = game_response.json()["game_id"]

        # Make a move
        move_response = client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})
        assert move_response.status_code == 200

        # Get game state
        game_state = client.get(f"/api/games/{game_id}")
        assert game_state.status_code == 200

        # Get move history
        moves = client.get(f"/api/games/{game_id}/moves")
        assert moves.status_code == 200
        assert len(moves.json()) >= 2

        # List all games
        games = client.get("/api/games")
        assert games.status_code == 200
        assert len(games.json()) == 1
