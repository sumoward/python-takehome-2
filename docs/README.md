# Tic-Tac-Toe REST API - Problem Analysis

> Historical design notes. Use the [current project README](../README.md) for
> installation, API routes, and test commands.

## Problem Overview

Build a REST API service that enables users to play Tic-Tac-Toe (Noughts and Crosses) against a computer opponent through HTTP endpoints.

## Core Requirements

### 1. Game Mechanics
- **Game Board**: 3×3 grid
- **Players**: Human (X) vs Computer (O)
- **Win Condition**: Three marks in a row (horizontal, vertical, or diagonal)
- **Computer AI**: Random move selection (no complex AI needed)

### 2. API Endpoints Required

#### POST /games
- Create a new game
- Return unique game ID
- Initialize empty 3×3 board

#### POST /games/{game_id}/moves
- Accept move coordinates `{"x": int, "y": int}` (0-2 range)
- Validate move legality
- Apply player move
- Computer makes counter-move automatically
- Return updated board state
- Check for win/draw conditions

#### GET /games/{game_id}/moves
- Return chronologically ordered list of all moves in a game
- Include move number, player, coordinates, timestamp

#### GET /games
- Return chronologically ordered list of all games
- Include game ID, status, winner, created timestamp

## Technical Architecture

### Data Models

**Game Model:**
```python
- id: UUID
- board: List[List[str]]  # 3x3 grid
- status: Enum (IN_PROGRESS, WON_X, WON_O, DRAW)
- created_at: datetime
- updated_at: datetime
```

**Move Model:**
```python
- id: UUID
- game_id: UUID (foreign key)
- player: str ("X" or "O")
- x: int (0-2)
- y: int (0-2)
- move_number: int
- created_at: datetime
```

### Game Logic Components

1. **Board Validation**
   - Check if position is empty
   - Check if coordinates are in valid range (0-2)
   - Check if game is still in progress

2. **Win Detection**
   - Check all rows for three in a row
   - Check all columns for three in a row
   - Check both diagonals
   - Return winning player or None

3. **Draw Detection**
   - Check if board is full and no winner

4. **Computer Move Generator**
   - Find all empty positions
   - Select random position from available moves
   - Apply move to board

### Storage Strategy

**In-Memory Storage (Initial):**
- Dictionary-based storage for games and moves
- Fast for development and testing
- Data lost on restart (acceptable for challenge)

**Optional: SQLite Database:**
- Persistent storage
- Easy to set up
- No external dependencies
- Better for demonstrating real-world approach

## Technology Stack

### Core Framework
- **FastAPI**: Modern, fast, async-capable Python web framework
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server

### Testing
- **pytest**: Testing framework
- **pytest-xdist**: Parallel test execution
- **pytest-asyncio**: Async test support
- **httpx**: HTTP client for API testing
- **pytest-cov**: Code coverage

### Code Quality
- **ruff**: Fast Python linter and formatter
- **pre-commit**: Git hooks for automated checks
- **mypy**: Optional static type checking

### Documentation
- **OpenAPI/Swagger**: Auto-generated from FastAPI
- **ReDoc**: Alternative API documentation UI

### Stretch Goals
- **Dash/Plotly**: Interactive web UI for playing games
- **SQLAlchemy**: ORM for database operations

## API Design Decisions

### Response Formats

**Success Response:**
```json
{
  "game_id": "uuid",
  "board": [["X", ".", "."], [".", "O", "."], [".", ".", "."]],
  "status": "in_progress",
  "last_move": {"player": "O", "x": 1, "y": 1}
}
```

**Error Response:**
```json
{
  "detail": "Invalid move: position already occupied"
}
```

### HTTP Status Codes
- `200 OK`: Successful GET request
- `201 Created`: Game created successfully
- `400 Bad Request`: Invalid move or coordinates
- `404 Not Found`: Game not found
- `422 Unprocessable Entity`: Validation error

## Key Assumptions

1. **Single Player Mode Only**: No multiplayer functionality needed
2. **No Authentication**: All games are publicly accessible
3. **Player Always Goes First**: Player is always "X", computer is "O"
4. **Coordinates**: 0-indexed (0-2 for both x and y)
5. **Persistence**: In-memory storage acceptable (data loss on restart is okay)
6. **Computer AI**: Random moves are sufficient (no minimax algorithm)

## Trade-offs & Decisions

### 1. In-Memory vs Database
**Decision**: Start with in-memory, optionally add database
**Rationale**:
- Faster development
- No setup overhead
- Easy to swap out later
- Sufficient for challenge requirements

### 2. Synchronous vs Asynchronous
**Decision**: Use async/await throughout
**Rationale**:
- FastAPI is async-native
- Better scalability
- Good practice demonstration
- Minimal complexity overhead

### 3. Board Representation
**Decision**: List[List[str]] with "X", "O", "."
**Rationale**:
- Simple and readable
- Easy to serialize to JSON
- Matches challenge example format
- Intuitive for testing

### 4. Move Storage
**Decision**: Store all moves separately from game state
**Rationale**:
- Enables move history replay
- Supports chronological move listing
- Allows game state reconstruction
- Better for analytics/debugging

## Project Structure

```
python-takehome-2/
├── docs/                    # Documentation
│   ├── README.md           # This file
│   ├── acceptance_criteria.md
│   └── diary.md
├── prompts/                 # Prompt documentation
│   └── 01_initial_prompt.md
├── src/                     # Application source code
│   ├── __init__.py
│   ├── main.py             # FastAPI app entry point
│   ├── models.py           # Pydantic models
│   ├── game_logic.py       # Game logic functions
│   ├── storage.py          # Data storage layer
│   └── api/
│       ├── __init__.py
│       ├── games.py        # Game endpoints
│       └── moves.py        # Move endpoints
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── test_game_logic.py
│   ├── test_api.py
│   └── conftest.py
├── ui/                      # Dash UI (stretch goal)
│   └── app.py
├── .pre-commit-config.yaml  # Pre-commit hooks
├── pyproject.toml          # Project configuration
├── requirements.txt        # Dependencies
└── README.md               # Main project README

```

## Extra Features (Gee-Whizz Factor)

1. **Move History Visualization**: ASCII art board states for each move
2. **Game Statistics**: Win/loss/draw percentages
3. **Undo Move**: Allow taking back last move
4. **Difficulty Levels**: Easy (random), Medium (block wins), Hard (minimax)
5. **Interactive Web UI**: Dash-based interface for playing
6. **Game Export**: Download game history as JSON
7. **Replay Mode**: Step through game move-by-move
8. **Leaderboard**: Track player win rates (with session/cookie ID)

## Success Criteria

See `acceptance_criteria.md` for detailed testing checklist.

## Estimated Time Breakdown

- Setup & Configuration: 30 minutes
- Core Game Logic: 45 minutes
- API Implementation: 60 minutes
- Testing Suite: 45 minutes
- Documentation: 30 minutes
- UI (Stretch): 60 minutes
- **Total**: 3-4 hours (as recommended)
