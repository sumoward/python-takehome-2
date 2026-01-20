"""Game management endpoints.

Python 3.13+ optimized with native type unions.
"""

import logging
from uuid import UUID

from fastapi import APIRouter, HTTPException

from src.game_logic import board_to_string
from src.models import Game, GameListItem, GameResponse, GameStatus
from src.storage import storage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/games", tags=["games"])


@router.post("", response_model=GameResponse, status_code=201)
async def create_game(difficulty: str = "easy") -> GameResponse:
    """
    Create a new Tic-Tac-Toe game.

    Args:
        difficulty: AI difficulty level ("easy", "normal", or "hard")

    Returns:
        GameResponse with new game details
    """
    logger.info(f"Creating new game with difficulty: {difficulty}")

    if difficulty not in ["easy", "normal", "hard"]:
        logger.warning(f"Invalid difficulty requested: {difficulty}")
        raise HTTPException(status_code=400, detail="Invalid difficulty. Must be: easy, normal, or hard")

    game = Game(difficulty=difficulty)
    storage.create_game(game)

    logger.info(f"Game created successfully: {game.id}")

    return GameResponse(
        game_id=game.id,
        board=game.board,
        status=game.status,
        message=f"Game created! Difficulty: {difficulty}. You are X, make your move.\n\n{board_to_string(game.board)}",
    )


@router.get("", response_model=list[GameListItem])
async def list_games() -> list[GameListItem]:
    """
    List all games, chronologically ordered.

    Returns:
        List of game summaries
    """
    games = storage.get_all_games()

    game_list = []
    for game in games:
        winner = None
        if game.status == GameStatus.WON_X:
            winner = "X"
        elif game.status == GameStatus.WON_O:
            winner = "O"

        game_list.append(
            GameListItem(
                id=game.id,
                status=game.status,
                created_at=game.created_at,
                updated_at=game.updated_at,
                winner=winner,
            )
        )

    return game_list


@router.get("/{game_id}", response_model=GameResponse)
async def get_game(game_id: UUID) -> GameResponse:
    """
    Get details of a specific game.

    Args:
        game_id: UUID of the game

    Returns:
        GameResponse with current game state

    Raises:
        HTTPException: 404 if game not found
    """
    game = storage.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")

    winner = None
    if game.status == GameStatus.WON_X:
        winner = "X"
    elif game.status == GameStatus.WON_O:
        winner = "O"

    # Get last move
    moves = storage.get_moves(game_id)
    last_move = moves[-1] if moves else None

    return GameResponse(
        game_id=game.id,
        board=game.board,
        status=game.status,
        last_move=last_move,
        winner=winner,
        message=board_to_string(game.board),
    )
