"""FastAPI application entry point."""

from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.api.cheats import router as cheats_router
from src.api.games import router as games_router
from src.api.moves import router as moves_router
from src.models import Difficulty, Game
from src.storage import storage

app = FastAPI(
    title="Tic-Tac-Toe API",
    description="""
    A REST API for playing Tic-Tac-Toe (Noughts and Crosses) against a computer opponent.

    ## Features
    * Create new games
    * Make moves with automatic computer responses
    * View game history and move sequences
    * ASCII art board visualization
    * Three computer difficulty levels

    ## How to Play
    1. Create a new game: `POST /api/games`
    2. Make your move: `POST /api/games/{game_id}/moves` with e.g. `{"x": 1, "y": 1}`
    3. Computer responds automatically
    4. Continue until someone wins or it's a draw

    You are always **X** and go first. The computer is always **O**.
    """,
    version="0.2.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Mount static files and templates
# Use absolute paths to work regardless of working directory
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Include API routers with /api prefix
# Register cheats router first so /games/scoreboard is matched before /games/{game_id}
app.include_router(cheats_router, prefix="/api")
app.include_router(games_router, prefix="/api")
app.include_router(moves_router, prefix="/api")


# Web UI Routes
@app.get("/", response_class=HTMLResponse, tags=["ui"])
async def index(request: Request) -> HTMLResponse:
    """Home page with game setup."""
    return templates.TemplateResponse(request, "index.html")


@app.post("/play", response_class=RedirectResponse, status_code=303, tags=["ui"])
async def start_game(
    request: Request, difficulty: Annotated[Difficulty, Form()] = "easy"
) -> RedirectResponse:
    """Start a new game and redirect to its read-only page."""
    game = storage.create_game(Game(difficulty=difficulty))
    return RedirectResponse(request.url_for("play_game", game_id=game.id).path, status_code=303)


@app.get("/play/{game_id}", response_class=HTMLResponse, tags=["ui"])
async def play_game(request: Request, game_id: UUID) -> HTMLResponse:
    """Show the current game board."""
    game = storage.get_game(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")

    return templates.TemplateResponse(
        request,
        "game.html",
        {
            "game_id": str(game.id),
            "board": game.board,
            "status": game.status.value,
            "difficulty": game.difficulty,
            "move_count": len(storage.get_moves(game_id)),
            "god_mode": game.god_mode,
        },
    )


@app.get("/games", response_class=HTMLResponse, tags=["ui"])
async def list_games_ui(request: Request) -> HTMLResponse:
    """Show list of all games."""
    games = storage.get_all_games()
    return templates.TemplateResponse(request, "games_list.html", {"games": games})


# API Info endpoint
@app.get("/api", tags=["root"])
async def api_root() -> dict[str, str]:
    """
    API root endpoint with information.

    Returns:
        Welcome message and documentation links
    """
    return {
        "message": "Welcome to Tic-Tac-Toe API!",
        "docs": "/docs",
        "redoc": "/redoc",
        "ui": "/",
        "version": app.version,
    }


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Status of the service
    """
    return {"status": "healthy"}
