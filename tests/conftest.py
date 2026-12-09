"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models import Board, Difficulty
from src.storage import storage


@pytest.fixture
def client() -> TestClient:
    """
    Create a test client for the FastAPI app.

    Returns:
        TestClient instance
    """
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage() -> None:
    """Clear storage before each test."""
    storage.clear()


@pytest.fixture
def predictable_reply(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reserve the top row and center for moves scripted by API tests."""

    def reply(board: Board, _difficulty: Difficulty) -> tuple[int, int]:
        return next((x, y) for x, y in ((0, 2), (2, 2)) if board[y][x] == ".")

    monkeypatch.setattr("src.api.moves.get_computer_move", reply)
