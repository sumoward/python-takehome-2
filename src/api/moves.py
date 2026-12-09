"""Move management endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from src.game_logic import (
    board_to_string,
    check_winner,
    get_computer_move,
    is_draw,
    make_move,
)
from src.models import GameResponse, GameStatus, Move, MoveRequest
from src.storage import storage

router = APIRouter(prefix="/games", tags=["moves"])


@router.post("/{game_id}/moves", response_model=GameResponse)
async def make_player_move(game_id: UUID, move_request: MoveRequest) -> GameResponse:
    """
    Make a move in the game. Computer will automatically respond.

    Args:
        game_id: UUID of the game
        move_request: Move coordinates

    Returns:
        GameResponse with updated board state after both moves

    Raises:
        HTTPException: 404 if game not found, 400 if move is invalid
    """
    game = storage.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")

    # Check if game is already over
    if game.status != GameStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=400,
            detail=f"Game is already finished with status: {game.status}",
        )

    # Get current move count
    existing_moves = storage.get_moves(game_id)
    move_number = len(existing_moves) + 1

    # Make player move
    try:
        game.board = make_move(game.board, move_request.x, move_request.y, "X")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    # Record player move
    player_move = Move(
        game_id=game_id,
        player="X",
        x=move_request.x,
        y=move_request.y,
        move_number=move_number,
    )
    storage.add_move(player_move)

    # Check for player win
    winner = check_winner(game.board)
    if winner == "X":
        game.status = GameStatus.WON_X
        storage.update_game(game)
        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            last_move=player_move,
            winner="X",
            message=f"Congratulations! You won!\n\n{board_to_string(game.board)}",
        )

    # Check for draw after player move
    if is_draw(game.board):
        game.status = GameStatus.DRAW
        storage.update_game(game)
        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            last_move=player_move,
            message=f"Game ended in a draw!\n\n{board_to_string(game.board)}",
        )

    # Computer makes a move
    computer_position = get_computer_move(game.board, game.difficulty)
    if computer_position is None:
        # Board is full (shouldn't happen due to draw check above)
        game.status = GameStatus.DRAW
        storage.update_game(game)
        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            last_move=player_move,
            message=f"Game ended in a draw!\n\n{board_to_string(game.board)}",
        )

    computer_x, computer_y = computer_position
    game.board = make_move(game.board, computer_x, computer_y, "O")

    # Record computer move
    computer_move = Move(
        game_id=game_id,
        player="O",
        x=computer_x,
        y=computer_y,
        move_number=move_number + 1,
    )
    storage.add_move(computer_move)

    # Check for computer win (unless god mode is enabled)
    winner = check_winner(game.board)
    if winner == "O":
        if game.god_mode:
            # In god mode, convert loss to draw
            game.status = GameStatus.DRAW
            storage.update_game(game)
            return GameResponse(
                game_id=game.id,
                board=game.board,
                status=game.status,
                last_move=computer_move,
                message=(
                    "God Mode saved you from defeat! Game ends in a draw.\n\n"
                    f"{board_to_string(game.board)}"
                ),
            )
        else:
            game.status = GameStatus.WON_O
            storage.update_game(game)
            return GameResponse(
                game_id=game.id,
                board=game.board,
                status=game.status,
                last_move=computer_move,
                winner="O",
                message=f"Computer wins! Better luck next time.\n\n{board_to_string(game.board)}",
            )

    # Check for draw after computer move
    if is_draw(game.board):
        game.status = GameStatus.DRAW
        storage.update_game(game)
        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            last_move=computer_move,
            message=f"Game ended in a draw!\n\n{board_to_string(game.board)}",
        )

    # Game continues
    storage.update_game(game)
    return GameResponse(
        game_id=game.id,
        board=game.board,
        status=game.status,
        last_move=computer_move,
        message=f"Your turn!\n\n{board_to_string(game.board)}",
    )


@router.get("/{game_id}/moves", response_model=list[Move])
async def get_game_moves(game_id: UUID) -> list[Move]:
    """
    Get all moves for a game, chronologically ordered.

    Args:
        game_id: UUID of the game

    Returns:
        List of moves

    Raises:
        HTTPException: 404 if game not found
    """
    try:
        moves = storage.get_moves(game_id)
        return moves
    except KeyError as e:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found") from e
