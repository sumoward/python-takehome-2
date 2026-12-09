"""Tests for game logic functions."""

import pytest

from src.game_logic import (
    board_to_string,
    check_winner,
    create_empty_board,
    get_computer_move,
    get_empty_positions,
    get_hint,
    is_board_full,
    is_draw,
    is_valid_move,
    make_move,
)


def test_no_hint_on_full_board() -> None:
    board = [["X", "O", "X"], ["O", "X", "X"], ["O", "X", "O"]]
    assert get_hint(board, "O") is None


class TestCheckWinner:
    """Tests for win detection."""

    def test_horizontal_win_row_0(self) -> None:
        """Test horizontal win in first row."""
        board = [["X", "X", "X"], ["O", "O", "."], [".", ".", "."]]
        assert check_winner(board) == "X"

    def test_horizontal_win_row_1(self) -> None:
        """Test horizontal win in second row."""
        board = [["X", "O", "."], ["O", "O", "O"], ["X", "X", "."]]
        assert check_winner(board) == "O"

    def test_horizontal_win_row_2(self) -> None:
        """Test horizontal win in third row."""
        board = [["O", "O", "X"], ["X", ".", "."], ["X", "X", "X"]]
        assert check_winner(board) == "X"

    def test_vertical_win_col_0(self) -> None:
        """Test vertical win in first column."""
        board = [["O", "X", "X"], ["O", "X", "."], ["O", ".", "."]]
        assert check_winner(board) == "O"

    def test_vertical_win_col_1(self) -> None:
        """Test vertical win in second column."""
        board = [["X", "O", "X"], [".", "O", "."], ["X", "O", "."]]
        assert check_winner(board) == "O"

    def test_vertical_win_col_2(self) -> None:
        """Test vertical win in third column."""
        board = [["O", "O", "X"], [".", "X", "X"], ["O", ".", "X"]]
        assert check_winner(board) == "X"

    def test_diagonal_win_top_left_to_bottom_right(self) -> None:
        """Test diagonal win from top-left to bottom-right."""
        board = [["X", "O", "O"], [".", "X", "."], ["O", ".", "X"]]
        assert check_winner(board) == "X"

    def test_diagonal_win_top_right_to_bottom_left(self) -> None:
        """Test diagonal win from top-right to bottom-left."""
        board = [["O", "X", "O"], ["X", "O", "."], ["O", ".", "X"]]
        assert check_winner(board) == "O"

    def test_no_winner(self) -> None:
        """Test board with no winner."""
        board = [["X", "O", "X"], ["O", "X", "."], [".", ".", "."]]
        assert check_winner(board) is None

    def test_empty_board(self) -> None:
        """Test empty board has no winner."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert check_winner(board) is None


class TestBoardFull:
    """Tests for board full detection."""

    def test_full_board(self) -> None:
        """Test completely filled board."""
        board = [["X", "O", "X"], ["O", "X", "O"], ["O", "X", "X"]]
        assert is_board_full(board) is True

    def test_empty_board(self) -> None:
        """Test empty board."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert is_board_full(board) is False

    def test_partially_filled_board(self) -> None:
        """Test partially filled board."""
        board = [["X", "O", "."], ["O", "X", "."], [".", ".", "."]]
        assert is_board_full(board) is False


class TestDraw:
    """Tests for draw detection."""

    def test_draw_full_board_no_winner(self) -> None:
        """Test draw condition."""
        board = [["X", "O", "X"], ["X", "O", "O"], ["O", "X", "X"]]
        assert is_draw(board) is True

    def test_not_draw_winner_exists(self) -> None:
        """Test not a draw when winner exists."""
        board = [["X", "X", "X"], ["O", "O", "X"], ["O", "X", "O"]]
        assert is_draw(board) is False

    def test_not_draw_board_not_full(self) -> None:
        """Test not a draw when board not full."""
        board = [["X", "O", "."], ["O", "X", "."], [".", ".", "."]]
        assert is_draw(board) is False


class TestValidMove:
    """Tests for move validation."""

    def test_valid_move_empty_center(self) -> None:
        """Test valid move to center."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert is_valid_move(board, 1, 1) is True

    def test_invalid_move_occupied(self) -> None:
        """Test invalid move to occupied position."""
        board = [["X", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert is_valid_move(board, 0, 0) is False

    def test_invalid_move_out_of_bounds_negative(self) -> None:
        """Test invalid move with negative coordinates."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert is_valid_move(board, -1, 0) is False

    def test_invalid_move_out_of_bounds_too_large(self) -> None:
        """Test invalid move with coordinates too large."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        assert is_valid_move(board, 3, 2) is False


class TestMakeMove:
    """Tests for applying moves."""

    def test_make_valid_move_x(self) -> None:
        """Test making a valid move for player X."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        new_board = make_move(board, 1, 1, "X")
        assert new_board[1][1] == "X"
        # Ensure original board unchanged
        assert board[1][1] == "."

    def test_make_valid_move_o(self) -> None:
        """Test making a valid move for player O."""
        board = [["X", ".", "."], [".", ".", "."], [".", ".", "."]]
        new_board = make_move(board, 0, 1, "O")
        assert new_board[1][0] == "O"

    def test_make_invalid_move_raises_error(self) -> None:
        """Test making an invalid move raises ValueError."""
        board = [["X", ".", "."], [".", ".", "."], [".", ".", "."]]
        with pytest.raises(ValueError, match="Invalid move"):
            make_move(board, 0, 0, "O")


class TestEmptyPositions:
    """Tests for finding empty positions."""

    def test_all_empty(self) -> None:
        """Test finding all positions when board is empty."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        positions = get_empty_positions(board)
        assert len(positions) == 9
        assert (0, 0) in positions
        assert (2, 2) in positions

    def test_some_empty(self) -> None:
        """Test finding empty positions on partially filled board."""
        board = [["X", "O", "."], [".", "X", "."], ["O", ".", "."]]
        positions = get_empty_positions(board)
        assert len(positions) == 5
        assert (2, 0) in positions
        assert (0, 1) in positions

    def test_none_empty(self) -> None:
        """Test no empty positions on full board."""
        board = [["X", "O", "X"], ["O", "X", "O"], ["O", "X", "X"]]
        positions = get_empty_positions(board)
        assert len(positions) == 0


class TestComputerMove:
    """Tests for computer move generation."""

    def test_computer_finds_valid_move(self) -> None:
        """Test computer selects a valid empty position."""
        board = [["X", "O", "."], [".", "X", "."], ["O", ".", "."]]
        move = get_computer_move(board)
        assert move is not None
        x, y = move
        assert board[y][x] == "."

    def test_computer_no_move_on_full_board(self) -> None:
        """Test computer returns None when board is full."""
        board = [["X", "O", "X"], ["O", "X", "O"], ["O", "X", "X"]]
        move = get_computer_move(board)
        assert move is None

    def test_computer_only_one_option(self) -> None:
        """Test computer selects the only available position."""
        board = [["X", "O", "X"], ["O", "X", "O"], ["O", "X", "."]]
        move = get_computer_move(board)
        assert move == (2, 2)


class TestBoardVisualization:
    """Tests for board string representation."""

    def test_empty_board_visualization(self) -> None:
        """Test ASCII art for empty board."""
        board = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
        result = board_to_string(board)
        assert "┌───┬───┬───┐" in result
        assert "└───┴───┴───┘" in result

    def test_partial_board_visualization(self) -> None:
        """Test ASCII art with some moves."""
        board = [["X", "O", "."], [".", "X", "."], ["O", ".", "."]]
        result = board_to_string(board)
        assert "X" in result
        assert "O" in result


class TestCreateEmptyBoard:
    """Tests for board creation."""

    def test_creates_correct_size(self) -> None:
        """Test creating a 3x3 board."""
        board = create_empty_board()
        assert len(board) == 3
        assert all(len(row) == 3 for row in board)

    def test_all_cells_empty(self) -> None:
        """Test all cells are initialized to '.'."""
        board = create_empty_board()
        assert all(cell == "." for row in board for cell in row)
