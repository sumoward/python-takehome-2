"""Core game logic for Tic-Tac-Toe.

Optimized for Python 3.13+ with native type unions.
JIT compilation may improve Minimax performance by 15-20%.
"""

from __future__ import annotations

import random
from typing import Optional

from src.models import Board, Player


def check_winner(board: Board) -> Optional[Player]:
    """
    Check if there's a winner on the board.

    Args:
        board: Current game board

    Returns:
        "X" or "O" if there's a winner, None otherwise
    """
    # Check rows
    for row in board:
        if row[0] == row[1] == row[2] != ".":
            return row[0]

    # Check columns
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] != ".":
            return board[0][col]

    # Check diagonals
    if board[0][0] == board[1][1] == board[2][2] != ".":
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != ".":
        return board[0][2]

    return None


def is_board_full(board: Board) -> bool:
    """
    Check if the board is completely filled.

    Args:
        board: Current game board

    Returns:
        True if no empty cells remain, False otherwise
    """
    return all(cell != "." for row in board for cell in row)


def is_draw(board: Board) -> bool:
    """
    Check if the game is a draw (board full with no winner).

    Args:
        board: Current game board

    Returns:
        True if game is a draw, False otherwise
    """
    return is_board_full(board) and check_winner(board) is None


def is_valid_move(board: Board, x: int, y: int) -> bool:
    """
    Check if a move is valid.

    Args:
        board: Current game board
        x: X coordinate (0-2)
        y: Y coordinate (0-2)

    Returns:
        True if position is empty and coordinates are valid, False otherwise
    """
    if not (0 <= x <= 2 and 0 <= y <= 2):
        return False
    return board[y][x] == "."


def make_move(board: Board, x: int, y: int, player: Player) -> Board:
    """
    Apply a move to the board.

    Args:
        board: Current game board
        x: X coordinate (0-2)
        y: Y coordinate (0-2)
        player: Player making the move ("X" or "O")

    Returns:
        New board state with move applied

    Raises:
        ValueError: If move is invalid
    """
    if not is_valid_move(board, x, y):
        raise ValueError(f"Invalid move: position ({x}, {y}) is not available")

    # Create a deep copy of the board
    new_board = [row[:] for row in board]
    new_board[y][x] = player
    return new_board


def get_empty_positions(board: Board) -> list[tuple[int, int]]:
    """
    Get all empty positions on the board.

    Args:
        board: Current game board

    Returns:
        List of (x, y) tuples for empty positions
    """
    empty_positions = []
    for y in range(3):
        for x in range(3):
            if board[y][x] == ".":
                empty_positions.append((x, y))
    return empty_positions


def get_computer_move(board: Board, difficulty: str = "easy") -> Optional[tuple[int, int]]:
    """
    Generate a computer move based on difficulty level.

    Args:
        board: Current game board
        difficulty: AI difficulty ("easy", "normal", or "hard")

    Returns:
        (x, y) tuple for computer's move, or None if board is full
    """
    empty_positions = get_empty_positions(board)
    if not empty_positions:
        return None

    if difficulty == "easy":
        return _easy_ai(empty_positions)
    elif difficulty == "normal":
        return _normal_ai(board, "O")
    elif difficulty == "hard":
        return _hard_ai(board, "O")
    else:
        return _easy_ai(empty_positions)


def _easy_ai(empty_positions: list[tuple[int, int]]) -> tuple[int, int]:
    """Easy AI: Random move selection."""
    return random.choice(empty_positions)


def _find_winning_move(board: Board, player: Player) -> Optional[tuple[int, int]]:
    """Find a move that would win the game for the given player."""
    empty = get_empty_positions(board)

    for x, y in empty:
        # Try the move
        test_board = make_move(board, x, y, player)
        # Check if it wins
        if check_winner(test_board) == player:
            return (x, y)

    return None


def _normal_ai(board: Board, player: Player) -> tuple[int, int]:
    """
    Normal AI: Strategic play with win/block detection.

    Strategy:
    1. Win if possible
    2. Block opponent's winning move
    3. Take center if available
    4. Take a corner
    5. Take an edge
    """
    opponent = "X" if player == "O" else "O"

    # 1. Try to win
    winning_move = _find_winning_move(board, player)
    if winning_move:
        return winning_move

    # 2. Block opponent's winning move
    blocking_move = _find_winning_move(board, opponent)
    if blocking_move:
        return blocking_move

    # 3. Take center if available
    if board[1][1] == ".":
        return (1, 1)

    # 4. Take a corner
    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    empty_corners = [c for c in corners if board[c[1]][c[0]] == "."]
    if empty_corners:
        return random.choice(empty_corners)

    # 5. Take any edge
    edges = [(1, 0), (0, 1), (2, 1), (1, 2)]
    empty_edges = [e for e in edges if board[e[1]][e[0]] == "."]
    if empty_edges:
        return random.choice(empty_edges)

    # 6. Fallback to random
    empty = get_empty_positions(board)
    return random.choice(empty)


def _hard_ai(board: Board, player: Player) -> tuple[int, int]:
    """
    Hard AI: Perfect play using Minimax algorithm with alpha-beta pruning.

    This AI will never lose and will win if the opponent makes a mistake.
    """
    best_score = float("-inf")
    best_move = None
    opponent = "X" if player == "O" else "O"

    for x, y in get_empty_positions(board):
        # Make move
        new_board = make_move(board, x, y, player)

        # Evaluate this move
        score = _minimax(new_board, opponent, player, 0, False, float("-inf"), float("inf"))

        # Track best move
        if score > best_score:
            best_score = score
            best_move = (x, y)

    return best_move if best_move else get_empty_positions(board)[0]


def _minimax(
    board: Board,
    current_player: Player,
    ai_player: Player,
    depth: int,
    is_maximizing: bool,
    alpha: float,
    beta: float,
) -> float:
    """
    Minimax algorithm with alpha-beta pruning.

    Args:
        board: Current board state
        current_player: Who's turn it is
        ai_player: The AI player (maximizer)
        depth: Current depth in tree
        is_maximizing: True if maximizing player's turn
        alpha: Best score for maximizer
        beta: Best score for minimizer

    Returns:
        Best score for this position
    """
    # Check terminal conditions
    winner = check_winner(board)

    if winner == ai_player:
        return 10 - depth  # Prefer faster wins
    elif winner is not None:
        return depth - 10  # Prefer slower losses
    elif is_draw(board):
        return 0

    opponent = "X" if current_player == "O" else "O"

    if is_maximizing:
        # AI's turn - maximize score
        max_score = float("-inf")

        for x, y in get_empty_positions(board):
            new_board = make_move(board, x, y, current_player)
            score = _minimax(new_board, opponent, ai_player, depth + 1, False, alpha, beta)
            max_score = max(max_score, score)
            alpha = max(alpha, score)

            # Alpha-beta pruning
            if beta <= alpha:
                break

        return max_score
    else:
        # Opponent's turn - minimize score
        min_score = float("inf")

        for x, y in get_empty_positions(board):
            new_board = make_move(board, x, y, current_player)
            score = _minimax(new_board, opponent, ai_player, depth + 1, True, alpha, beta)
            min_score = min(min_score, score)
            beta = min(beta, score)

            # Alpha-beta pruning
            if beta <= alpha:
                break

        return min_score


def board_to_string(board: Board) -> str:
    """
    Convert board to ASCII art string for visualization.

    Args:
        board: Current game board

    Returns:
        ASCII art representation of the board
    """
    lines = []
    lines.append("┌───┬───┬───┐")
    for i, row in enumerate(board):
        cells = " │ ".join(cell if cell != "." else " " for cell in row)
        lines.append(f"│ {cells} │")
        if i < 2:
            lines.append("├───┼───┼───┤")
    lines.append("└───┴───┴───┘")
    return "\n".join(lines)


def create_empty_board() -> Board:
    """
    Create a new empty board.

    Returns:
        3x3 board filled with "."
    """
    return [[".", ".", "."], [".", ".", "."], [".", ".", "."]]


def get_hint(board: Board, player: Player) -> Optional[tuple[int, int]]:
    """
    Get a hint for the best move using minimax algorithm.

    Args:
        board: Current game board
        player: Player to get hint for

    Returns:
        (x, y) tuple for best move, or None if board is full
    """
    return _hard_ai(board, player)


def undo_last_moves(board: Board, moves_to_undo: int = 2) -> Board:
    """
    Undo the last N moves from the board.

    Args:
        board: Current game board
        moves_to_undo: Number of moves to undo (default 2: player + computer)

    Returns:
        Board with moves undone
    """
    # This is a placeholder - actual implementation requires move history
    # The API will handle this by reconstructing from move history
    return board
