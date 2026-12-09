"""In-memory storage for games and moves."""

from __future__ import annotations

from uuid import UUID

from src.models import Game, GameStatus, Move, Scoreboard, utc_now


class GameStorage:
    """In-memory storage for games and moves."""

    def __init__(self) -> None:
        """Initialize storage."""
        self._games: dict[UUID, Game] = {}
        self._moves: dict[UUID, list[Move]] = {}

    def create_game(self, game: Game) -> Game:
        """
        Store a new game.

        Args:
            game: Game to store

        Returns:
            The stored game
        """
        self._games[game.id] = game
        self._moves[game.id] = []
        return game

    def get_game(self, game_id: UUID) -> Game | None:
        """
        Retrieve a game by ID.

        Args:
            game_id: UUID of the game

        Returns:
            Game if found, None otherwise
        """
        return self._games.get(game_id)

    def update_game(self, game: Game) -> Game:
        """
        Update an existing game.

        Args:
            game: Game to update

        Returns:
            The updated game

        Raises:
            KeyError: If game doesn't exist
        """
        if game.id not in self._games:
            raise KeyError(f"Game {game.id} not found")
        game.updated_at = utc_now()
        self._games[game.id] = game
        return game

    def get_all_games(self) -> list[Game]:
        """
        Get all games, ordered by creation time.

        Returns:
            List of games, chronologically ordered
        """
        return sorted(self._games.values(), key=lambda g: g.created_at)

    def add_move(self, move: Move) -> Move:
        """
        Store a move for a game.

        Args:
            move: Move to store

        Returns:
            The stored move

        Raises:
            KeyError: If game doesn't exist
        """
        if move.game_id not in self._games:
            raise KeyError(f"Game {move.game_id} not found")
        if move.game_id not in self._moves:
            self._moves[move.game_id] = []
        self._moves[move.game_id].append(move)
        return move

    def get_moves(self, game_id: UUID) -> list[Move]:
        """
        Get all moves for a game, chronologically ordered.

        Args:
            game_id: UUID of the game

        Returns:
            List of moves, chronologically ordered

        Raises:
            KeyError: If game doesn't exist
        """
        if game_id not in self._games:
            raise KeyError(f"Game {game_id} not found")
        return sorted(self._moves.get(game_id, []), key=lambda m: m.move_number)

    def clear(self) -> None:
        """Clear all stored data (useful for testing)."""
        self._games.clear()
        self._moves.clear()

    def replace_moves(self, game_id: UUID, moves: list[Move]) -> None:
        """Replace the history of an existing game."""
        if game_id not in self._games:
            raise KeyError(f"Game {game_id} not found")
        self._moves[game_id] = moves.copy()

    def get_scoreboard(self) -> Scoreboard:
        """
        Calculate scoreboard statistics from all games.

        Returns:
            Scoreboard with win/loss/draw statistics
        """
        games = self.get_all_games()
        wins = sum(1 for g in games if g.status == GameStatus.WON_X)
        losses = sum(1 for g in games if g.status == GameStatus.WON_O)
        draws = sum(1 for g in games if g.status == GameStatus.DRAW)
        total = len(games)
        win_rate = wins / total if total > 0 else 0.0

        # Sum up all cheats used
        total_hints = sum(g.hints_used for g in games)
        total_undos = sum(g.undos_used for g in games)

        return Scoreboard(
            wins=wins,
            losses=losses,
            draws=draws,
            total_games=total,
            win_rate=win_rate,
            hints_used=total_hints,
            undos_used=total_undos,
        )


# Global storage instance
storage = GameStorage()
