"""Cheat system endpoints.

Adds fun and engaging cheats to help players win.
"""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from src.game_logic import check_winner, get_computer_move, get_hint, is_draw, make_move
from src.models import CheatRequest, GameResponse, GameStatus, Scoreboard
from src.storage import storage

router = APIRouter(prefix="/games", tags=["cheats"])


@router.post("/{game_id}/cheat")
async def use_cheat(game_id: UUID, cheat_request: CheatRequest) -> GameResponse:
    """
    Use a cheat in the game.

    Args:
        game_id: UUID of the game
        cheat_request: Type of cheat to use

    Returns:
        GameResponse with updated game state

    Raises:
        HTTPException: 404 if game not found, 400 if cheat cannot be used
    """
    game = storage.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")

    if game.status != GameStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="Game is already over")

    # Enable cheats if not already enabled
    if not game.cheats_enabled:
        game.cheats_enabled = True

    cheat_type = cheat_request.cheat_type

    if cheat_type == "god_mode":
        game.god_mode = not game.god_mode
        storage.update_game(game)
        message = f"God Mode {'ENABLED' if game.god_mode else 'DISABLED'}! You will {'never lose' if game.god_mode else 'play normally'}."
        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            message=message,
        )

    elif cheat_type == "hint":
        hint = get_hint(game.board, "X")
        if not hint:
            raise HTTPException(status_code=400, detail="No hint available")

        game.hints_used += 1
        storage.update_game(game)

        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            message=f"💡 Hint: Try position ({hint[0]}, {hint[1]}) for the best move!",
        )

    elif cheat_type == "undo":
        moves = storage.get_moves(game_id)
        if len(moves) < 2:
            raise HTTPException(
                status_code=400, detail="Not enough moves to undo (need at least 2)"
            )

        # Remove last 2 moves (player and computer)
        moves_to_keep = moves[:-2]

        # Reconstruct board from remaining moves
        from src.game_logic import create_empty_board

        new_board = create_empty_board()
        for move in moves_to_keep:
            new_board = make_move(new_board, move.x, move.y, move.player)

        game.board = new_board
        game.status = GameStatus.IN_PROGRESS
        game.undos_used += 1

        # Update move list
        storage._moves[game_id] = moves_to_keep

        storage.update_game(game)

        return GameResponse(
            game_id=game.id,
            board=game.board,
            status=game.status,
            message="⏪ Undid last 2 moves!",
        )

    raise HTTPException(status_code=400, detail=f"Unknown cheat type: {cheat_type}")


@router.get("/scoreboard", response_model=Scoreboard)
async def get_scoreboard() -> Scoreboard:
    """
    Get the player's scoreboard statistics.

    Returns:
        Scoreboard with wins, losses, draws, and cheat usage
    """
    return storage.get_scoreboard()
