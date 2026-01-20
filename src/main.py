"""FastAPI application entry point.

Optimized for Python 3.13+ with native type unions and improved asyncio performance.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.api.games import router as games_router
from src.api.moves import router as moves_router
from src.api.cheats import router as cheats_router
from src.models import Game
from src.storage import storage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('tictactoe.log')
    ]
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Tic-Tac-Toe API",
    description="""
    A REST API for playing Tic-Tac-Toe (Noughts and Crosses) against a computer opponent.

    ## Features
    * Create new games
    * Make moves with automatic computer responses
    * View game history and move sequences
    * ASCII art board visualization
    * Random computer opponent

    ## How to Play
    1. Create a new game: `POST /games`
    2. Make your move: `POST /games/{game_id}/moves` with `{"x": 0-2, "y": 0-2}`
    3. Computer responds automatically
    4. Continue until someone wins or it's a draw

    You are always **X** and go first. The computer is always **O**.
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with timing information."""
    start_time = datetime.now()
    logger.info(f"Request started: {request.method} {request.url.path}")

    response = await call_next(request)

    duration = (datetime.now() - start_time).total_seconds()
    logger.info(
        f"Request completed: {request.method} {request.url.path} "
        f"Status: {response.status_code} Duration: {duration:.3f}s"
    )

    return response


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Log application startup."""
    logger.info("=" * 50)
    logger.info("Tic-Tac-Toe API Starting Up")
    logger.info(f"Version: {app.version}")
    logger.info(f"Docs: http://localhost:8000/docs")
    logger.info("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """Log application shutdown and stats."""
    total_games = len(storage.get_all_games())
    logger.info("=" * 50)
    logger.info("Tic-Tac-Toe API Shutting Down")
    logger.info(f"Total games played: {total_games}")
    logger.info("=" * 50)


# CORS middleware for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
async def index(request: Request):
    """Home page with game setup."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/play", response_class=HTMLResponse, tags=["ui"])
async def play_game(request: Request, difficulty: str = "easy"):
    """Start a new game and show game board."""
    if difficulty not in ["easy", "normal", "hard"]:
        difficulty = "easy"

    # Create new game
    game = Game(difficulty=difficulty)
    storage.create_game(game)

    return templates.TemplateResponse(
        "game.html",
        {
            "request": request,
            "game_id": str(game.id),
            "board": game.board,
            "status": game.status.value,  # Convert enum to string
            "difficulty": difficulty,
            "move_count": 0,
        },
    )


@app.get("/games", response_class=HTMLResponse, tags=["ui"])
async def list_games_ui(request: Request):
    """Show list of all games."""
    games = storage.get_all_games()
    return templates.TemplateResponse(
        "games_list.html", {"request": request, "games": games}
    )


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
        "version": "0.1.0",
    }


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Status of the service
    """
    return {"status": "healthy"}
