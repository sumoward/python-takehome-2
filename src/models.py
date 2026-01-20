"""Data models for Tic-Tac-Toe game.

Requires Python 3.13+ for native type union syntax.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class GameStatus(str, Enum):
    """Possible game states."""

    IN_PROGRESS = "in_progress"
    WON_X = "won_x"
    WON_O = "won_o"
    DRAW = "draw"


# Type aliases using Python 3.13 native syntax
Player = Literal["X", "O"]
Cell = Literal["X", "O", "."]
Board = list[list[Cell]]
Difficulty = Literal["easy", "normal", "hard"]


class Move(BaseModel):
    """Represents a single move in the game."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "player": "X",
                "x": 1,
                "y": 1,
                "move_number": 1,
                "created_at": "2026-01-07T12:00:00",
            }
        }
    )

    id: UUID = Field(default_factory=uuid4)
    game_id: UUID
    player: Player
    x: int = Field(ge=0, le=2, description="X coordinate (0-2)")
    y: int = Field(ge=0, le=2, description="Y coordinate (0-2)")
    move_number: int = Field(ge=1, description="Sequential move number")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MoveRequest(BaseModel):
    """Request to make a move."""

    model_config = ConfigDict(json_schema_extra={"example": {"x": 1, "y": 1}})

    x: int = Field(ge=0, le=2, description="X coordinate (0-2)")
    y: int = Field(ge=0, le=2, description="Y coordinate (0-2)")


class Game(BaseModel):
    """Represents a game of Tic-Tac-Toe."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "board": [["X", ".", "."], [".", "O", "."], [".", ".", "."]],
                "status": "in_progress",
                "created_at": "2026-01-07T12:00:00",
                "updated_at": "2026-01-07T12:01:00",
            }
        }
    )

    id: UUID = Field(default_factory=uuid4)
    board: Board = Field(
        default_factory=lambda: [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
    )
    status: GameStatus = GameStatus.IN_PROGRESS
    difficulty: Difficulty = "easy"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    # Cheat system
    cheats_enabled: bool = False
    god_mode: bool = False  # Player cannot lose
    hints_used: int = 0
    undos_used: int = 0


class GameResponse(BaseModel):
    """Response after creating or updating a game."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "game_id": "123e4567-e89b-12d3-a456-426614174000",
                "board": [["X", ".", "."], [".", "O", "."], [".", ".", "."]],
                "status": "in_progress",
                "last_move": {
                    "id": "123e4567-e89b-12d3-a456-426614174002",
                    "game_id": "123e4567-e89b-12d3-a456-426614174000",
                    "player": "O",
                    "x": 1,
                    "y": 1,
                    "move_number": 2,
                    "created_at": "2026-01-07T12:00:00",
                },
                "winner": None,
                "message": None,
            }
        }
    )

    game_id: UUID
    board: Board
    status: GameStatus
    last_move: Optional[Move] = None
    winner: Optional[Player] = None
    message: Optional[str] = None


class GameListItem(BaseModel):
    """Summary of a game for listing."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "status": "won_x",
                "created_at": "2026-01-07T12:00:00",
                "updated_at": "2026-01-07T12:05:00",
                "winner": "X",
            }
        }
    )

    id: UUID
    status: GameStatus
    created_at: datetime
    updated_at: datetime
    winner: Optional[Player] = None


class Scoreboard(BaseModel):
    """Player scoreboard statistics."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "wins": 5,
                "losses": 3,
                "draws": 2,
                "total_games": 10,
                "win_rate": 0.5,
                "hints_used": 4,
                "undos_used": 2,
            }
        }
    )

    wins: int = 0
    losses: int = 0
    draws: int = 0
    total_games: int = 0
    win_rate: float = 0.0
    hints_used: int = 0
    undos_used: int = 0


class CheatRequest(BaseModel):
    """Request to enable/use a cheat."""

    model_config = ConfigDict(json_schema_extra={"example": {"cheat_type": "hint"}})

    cheat_type: Literal["hint", "undo", "god_mode"]
