"""Integration tests for scoreboard and cheat system."""

import pytest
from fastapi.testclient import TestClient


class TestScoreboard:
    """Tests for scoreboard functionality."""

    def test_empty_scoreboard(self, client: TestClient) -> None:
        """Test scoreboard with no games played."""
        response = client.get("/api/games/scoreboard")
        assert response.status_code == 200
        data = response.json()
        assert data["wins"] == 0
        assert data["losses"] == 0
        assert data["draws"] == 0
        assert data["total_games"] == 0
        assert data["win_rate"] == 0.0
        assert data["hints_used"] == 0
        assert data["undos_used"] == 0

    def test_scoreboard_after_one_game(self, client: TestClient) -> None:
        """Test scoreboard updates after completing one game."""
        import random

        random.seed(456)  # Make test deterministic

        # Create and play a game until it ends
        game_response = client.post("/api/games?difficulty=easy")
        game_id = game_response.json()["game_id"]

        # Play until game actually ends (make moves until board is full or someone wins)
        last_status = "in_progress"
        max_moves = 9  # Maximum possible moves in tic-tac-toe
        move_count = 0

        while last_status == "in_progress" and move_count < max_moves:
            # Get current board state
            game_data = client.get(f"/api/games/{game_id}").json()
            board = game_data["board"]
            last_status = game_data["status"]

            if last_status != "in_progress":
                break

            # Find an empty spot
            found = False
            for i in range(3):
                for j in range(3):
                    if board[i][j] == ".":
                        response = client.post(f"/api/games/{game_id}/moves", json={"x": i, "y": j})
                        if response.status_code == 200:
                            last_status = response.json()["status"]
                            found = True
                            move_count += 1
                            break
                if found:
                    break

        # Check scoreboard
        scoreboard = client.get("/api/games/scoreboard")
        data = scoreboard.json()
        assert data["total_games"] == 1

        # Verify one of the outcomes occurred (game must have ended)
        assert data["wins"] + data["losses"] + data["draws"] == 1

    def test_complete_game_with_player_win(self, client: TestClient) -> None:
        """Test a complete game where player wins and check scoreboard."""
        # Create game with easy difficulty for predictable behavior
        game_response = client.post("/api/games?difficulty=easy")
        game_id = game_response.json()["game_id"]

        # Play moves to win - try to get three in a row
        # We'll keep trying different positions until we win
        possible_moves = [
            (0, 0),
            (1, 0),
            (2, 0),  # Top row
            (0, 1),
            (1, 1),
            (2, 1),  # Middle row
            (0, 2),
            (1, 2),
            (2, 2),  # Bottom row
        ]

        game_status = "in_progress"
        move_index = 0

        # Keep making moves until game ends
        while game_status == "in_progress" and move_index < len(possible_moves):
            x, y = possible_moves[move_index]
            response = client.post(f"/api/games/{game_id}/moves", json={"x": x, "y": y})

            if response.status_code == 200:
                game_status = response.json()["status"]
            move_index += 1

        # Check final scoreboard
        scoreboard = client.get("/api/games/scoreboard")
        data = scoreboard.json()
        assert data["total_games"] == 1

        # Game should have ended one way or another
        if game_status == "won_x":
            assert data["wins"] == 1
            assert data["win_rate"] == 1.0
        elif game_status == "won_o":
            assert data["losses"] == 1
            assert data["win_rate"] == 0.0
        elif game_status == "draw":
            assert data["draws"] == 1
            assert data["win_rate"] == 0.0

    def test_multiple_games_scoreboard(self, client: TestClient) -> None:
        """Test scoreboard with multiple games played."""
        # Play 3 complete games
        for _ in range(3):
            game_response = client.post("/api/games?difficulty=easy")
            game_id = game_response.json()["game_id"]

            # Make moves until game ends
            moves = [(i % 3, i // 3) for i in range(9)]
            for x, y in moves:
                response = client.post(f"/api/games/{game_id}/moves", json={"x": x, "y": y})
                if response.status_code == 200:
                    if response.json()["status"] != "in_progress":
                        break

        # Check scoreboard
        scoreboard = client.get("/api/games/scoreboard")
        data = scoreboard.json()
        assert data["total_games"] == 3
        # All games should be accounted for
        assert data["wins"] + data["losses"] + data["draws"] == 3


class TestCheatSystem:
    """Tests for cheat functionality."""

    def test_use_hint_cheat(self, client: TestClient) -> None:
        """Test using hint cheat."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Use hint
        cheat_response = client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "hint"})
        assert cheat_response.status_code == 200
        data = cheat_response.json()
        assert "message" in data
        assert "Hint" in data["message"]
        # Message should contain coordinates
        assert "(" in data["message"] and ")" in data["message"]

    def test_use_god_mode_cheat(self, client: TestClient) -> None:
        """Test enabling god mode."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Enable god mode
        cheat_response = client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "god_mode"})
        assert cheat_response.status_code == 200
        data = cheat_response.json()
        assert "message" in data
        assert "God Mode" in data["message"]
        assert "ENABLED" in data["message"]

        # Disable god mode
        cheat_response2 = client.post(
            f"/api/games/{game_id}/cheat", json={"cheat_type": "god_mode"}
        )
        assert cheat_response2.status_code == 200
        data2 = cheat_response2.json()
        assert "DISABLED" in data2["message"]

    def test_use_undo_cheat(self, client: TestClient, predictable_reply: None) -> None:
        """Test using undo cheat."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Make two moves
        client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0})
        client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})

        # Use undo
        cheat_response = client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "undo"})
        assert cheat_response.status_code == 200
        data = cheat_response.json()
        assert "Undid" in data["message"]

        # Board should have fewer moves
        board = data["board"]
        filled_cells = sum(1 for row in board for cell in row if cell != ".")
        # After undo, should have 2 fewer marks (4 - 2 = 2)
        assert filled_cells == 2
        moves = client.get(f"/api/games/{game_id}/moves").json()
        assert [move["move_number"] for move in moves] == [1, 2]
        assert client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1}).status_code == 200
        moves = client.get(f"/api/games/{game_id}/moves").json()
        assert [move["move_number"] for move in moves] == [1, 2, 3, 4]

    def test_undo_without_enough_moves(self, client: TestClient) -> None:
        """Test undo fails when not enough moves."""
        game_response = client.post("/api/games")
        game_id = game_response.json()["game_id"]

        # Try to undo without making moves
        cheat_response = client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "undo"})
        assert cheat_response.status_code == 400
        assert "Not enough moves" in cheat_response.json()["detail"]

    def test_cheat_on_finished_game(self, client: TestClient) -> None:
        """Test that cheats (except god mode) fail on finished games."""
        game_response = client.post("/api/games?difficulty=easy")
        game_id = game_response.json()["game_id"]

        # Play until game ends
        moves = [(i % 3, i // 3) for i in range(9)]
        for x, y in moves:
            response = client.post(f"/api/games/{game_id}/moves", json={"x": x, "y": y})
            if response.status_code == 200:
                if response.json()["status"] != "in_progress":
                    break

        # Try to use hint on finished game
        cheat_response = client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "hint"})
        assert cheat_response.status_code == 400
        assert "already over" in cheat_response.json()["detail"]

    def test_cheat_nonexistent_game(self, client: TestClient) -> None:
        """Test using cheat on non-existent game."""
        fake_id = "123e4567-e89b-12d3-a456-426614174000"
        response = client.post(f"/api/games/{fake_id}/cheat", json={"cheat_type": "hint"})
        assert response.status_code == 404


class TestCompleteGameWithScoreboard:
    """Integration test for complete game with scoreboard tracking."""

    def test_full_game_without_cheats_updates_scoreboard(self, client: TestClient) -> None:
        """Test playing a full game and verifying scoreboard updates correctly."""
        # Check initial scoreboard
        initial_scoreboard = client.get("/api/games/scoreboard").json()
        initial_total = initial_scoreboard["total_games"]

        # Create and play a game
        game_response = client.post("/api/games?difficulty=easy")
        game_id = game_response.json()["game_id"]

        # Make strategic moves to try to win
        moves_sequence = [
            {"x": 0, "y": 0},  # X
            {"x": 1, "y": 0},  # X
            {"x": 2, "y": 0},  # X - try to win top row
            {"x": 0, "y": 1},  # X
            {"x": 1, "y": 1},  # X
            {"x": 2, "y": 1},  # X
            {"x": 0, "y": 2},  # X
            {"x": 1, "y": 2},  # X
            {"x": 2, "y": 2},  # X
        ]

        game_status = "in_progress"
        for move in moves_sequence:
            response = client.post(f"/api/games/{game_id}/moves", json=move)
            if response.status_code == 200:
                game_status = response.json()["status"]
                if game_status != "in_progress":
                    break

        # Verify game ended
        assert game_status != "in_progress"

        # Check final scoreboard
        final_scoreboard = client.get("/api/games/scoreboard").json()
        assert final_scoreboard["total_games"] == initial_total + 1

        # Verify the outcome is recorded
        if game_status == "won_x":
            assert final_scoreboard["wins"] == initial_scoreboard["wins"] + 1
        elif game_status == "won_o":
            assert final_scoreboard["losses"] == initial_scoreboard["losses"] + 1
        elif game_status == "draw":
            assert final_scoreboard["draws"] == initial_scoreboard["draws"] + 1

        # Verify no cheats were used
        assert final_scoreboard["hints_used"] == initial_scoreboard["hints_used"]
        assert final_scoreboard["undos_used"] == initial_scoreboard["undos_used"]

    def test_full_game_with_cheats_updates_scoreboard(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test playing a full game with cheats and verifying scoreboard tracks cheat usage."""
        # Check initial scoreboard
        initial_scoreboard = client.get("/api/games/scoreboard").json()
        initial_hints = initial_scoreboard["hints_used"]
        initial_undos = initial_scoreboard["undos_used"]

        # Create game
        monkeypatch.setattr("src.game_logic.random.choice", lambda choices: choices[0])
        game_response = client.post("/api/games?difficulty=easy")
        game_id = game_response.json()["game_id"]

        # Use hint cheat
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "hint"})

        # Make first move
        client.post(f"/api/games/{game_id}/moves", json={"x": 0, "y": 0})

        # Use another hint
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "hint"})

        # Make second move
        client.post(f"/api/games/{game_id}/moves", json={"x": 1, "y": 1})

        # Use undo cheat
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "undo"})

        # Enable god mode
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "god_mode"})

        # Continue playing until game ends
        remaining_moves = [
            {"x": 2, "y": 2},
            {"x": 0, "y": 1},
            {"x": 1, "y": 0},
            {"x": 2, "y": 0},
            {"x": 0, "y": 2},
        ]

        game_status = "in_progress"
        for move in remaining_moves:
            response = client.post(f"/api/games/{game_id}/moves", json=move)
            if response.status_code == 200:
                game_status = response.json()["status"]
                if game_status != "in_progress":
                    break

        # Check scoreboard after game
        final_scoreboard = client.get("/api/games/scoreboard").json()

        # Verify cheats were tracked
        assert final_scoreboard["hints_used"] == initial_hints + 2
        assert final_scoreboard["undos_used"] == initial_undos + 1

        # Verify game was completed
        assert final_scoreboard["total_games"] == initial_scoreboard["total_games"] + 1

    def test_god_mode_prevents_loss(self, client: TestClient) -> None:
        """Test that god mode converts losses to draws."""
        # Create game with hard difficulty (more likely to lose)
        game_response = client.post("/api/games?difficulty=hard")
        game_id = game_response.json()["game_id"]

        # Enable god mode immediately
        client.post(f"/api/games/{game_id}/cheat", json={"cheat_type": "god_mode"})

        # Make random moves
        moves_sequence = [
            {"x": 2, "y": 2},  # Corner
            {"x": 0, "y": 2},  # Another corner
            {"x": 2, "y": 0},  # Another corner
            {"x": 1, "y": 2},  # Edge
            {"x": 0, "y": 1},  # Edge
        ]

        game_status = "in_progress"
        last_response = None
        for move in moves_sequence:
            response = client.post(f"/api/games/{game_id}/moves", json=move)
            if response.status_code == 200:
                last_response = response
                game_status = response.json()["status"]
                if game_status != "in_progress":
                    break

        # With god mode on, we should never have a loss (won_o)
        # If the computer would have won, it becomes a draw
        if last_response and game_status != "in_progress":
            assert game_status != "won_o", "God mode should prevent losses!"
            # It should be either a win or a draw
            assert game_status in ["won_x", "draw"]

    def test_multiple_games_with_mixed_cheat_usage(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test playing multiple games with different cheat usage patterns."""
        initial_scoreboard = client.get("/api/games/scoreboard").json()
        monkeypatch.setattr("src.game_logic.random.choice", lambda choices: choices[0])

        # Game 1: No cheats
        game1 = client.post("/api/games?difficulty=easy").json()
        moves1 = [{"x": i % 3, "y": i // 3} for i in range(5)]
        for move in moves1:
            response = client.post(f"/api/games/{game1['game_id']}/moves", json=move)
            if response.status_code == 200 and response.json()["status"] != "in_progress":
                break

        # Game 2: With hints
        game2 = client.post("/api/games?difficulty=easy").json()
        client.post(f"/api/games/{game2['game_id']}/cheat", json={"cheat_type": "hint"})
        client.post(f"/api/games/{game2['game_id']}/moves", json={"x": 1, "y": 1})
        client.post(f"/api/games/{game2['game_id']}/cheat", json={"cheat_type": "hint"})
        moves2 = [{"x": 0, "y": 0}, {"x": 2, "y": 2}, {"x": 0, "y": 2}]
        for move in moves2:
            response = client.post(f"/api/games/{game2['game_id']}/moves", json=move)
            if response.status_code == 200 and response.json()["status"] != "in_progress":
                break

        # Game 3: With undo and god mode
        game3 = client.post("/api/games?difficulty=easy").json()
        client.post(f"/api/games/{game3['game_id']}/moves", json={"x": 0, "y": 0})
        client.post(f"/api/games/{game3['game_id']}/moves", json={"x": 1, "y": 1})
        client.post(f"/api/games/{game3['game_id']}/cheat", json={"cheat_type": "undo"})
        client.post(f"/api/games/{game3['game_id']}/cheat", json={"cheat_type": "god_mode"})
        moves3 = [{"x": 2, "y": 2}, {"x": 0, "y": 1}, {"x": 1, "y": 0}]
        for move in moves3:
            response = client.post(f"/api/games/{game3['game_id']}/moves", json=move)
            if response.status_code == 200 and response.json()["status"] != "in_progress":
                break

        # Check final scoreboard
        final_scoreboard = client.get("/api/games/scoreboard").json()

        # Should have 3 more games
        assert final_scoreboard["total_games"] == initial_scoreboard["total_games"] + 3

        # Should have tracked all cheats
        assert final_scoreboard["hints_used"] >= initial_scoreboard["hints_used"] + 2
        assert final_scoreboard["undos_used"] >= initial_scoreboard["undos_used"] + 1
