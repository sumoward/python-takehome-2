"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from src.main import app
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
