# Tic-Tac-Toe API

[![CI](https://github.com/sumoward/python-takehome-2/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/python-takehome-2/actions/workflows/ci.yml) [![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688.svg)](pyproject.toml)

Play noughts and crosses against the computer in your browser or through a FastAPI REST API. You play **X** and go first. Choose **easy** for random moves, **normal** for a tactical opponent, or **hard** for optimal play using minimax. The browser also offers hints, undo, and an optional god mode that turns a loss into a draw.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run these commands from the checkout. uv can provision Python and installs the exact versions in `uv.lock`; CI tests Python 3.13 and 3.14.

```sh
uv sync --locked --python 3.13
uv run --locked uvicorn src.main:app --host 127.0.0.1 --port 8000
```

Open [the game](http://127.0.0.1:8000/), [Swagger UI](http://127.0.0.1:8000/docs), or [ReDoc](http://127.0.0.1:8000/redoc). The browser's **All Games** page lets you revisit boards and inspect move history.

## REST examples

```sh
# Copy the returned game_id into the next command.
curl -X POST 'http://127.0.0.1:8000/api/games?difficulty=normal'

curl -X POST 'http://127.0.0.1:8000/api/games/<game_id>/moves' \
  -H 'Content-Type: application/json' -d '{"x":1,"y":1}'
```

`x` is the column and `y` the row, both zero-based JSON integers. Each valid move returns the board after the computer's reply, unless your move already ended the game. Empty cells are represented by `.`.

| Method and path | Purpose |
| --- | --- |
| `POST /api/games` | Start a game; optional `difficulty=easy\|normal\|hard` |
| `GET /api/games` | List games oldest first |
| `GET /api/games/{id}` | Read the current game |
| `POST /api/games/{id}/moves` | Make a move |
| `GET /api/games/{id}/moves` | List moves in turn order |
| `POST /api/games/{id}/cheat` | On an active game, send `{"cheat_type":"hint"}`, `undo`, or `god_mode` |
| `GET /api/games/scoreboard` | Read shared game and cheat totals |
| `GET /health` | Check that the process responds |

## Check your changes

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest --cov-fail-under=85
```

The app is a local demo: games, move history, and scores are process-local, shared between visitors, and lost on restart. Run a single worker, keep the default loopback bind, and don't expose it publicly without authentication, quotas, and persistent storage. Cross-origin access is not enabled. The scoreboard's win rate is wins divided by all games started, including games still in progress.

See the [original challenge](docs/original-challenge.md), the [historical submission notes](PROJECT_README.md), and the [solution wiki & lessons learned](wiki/Home.md) ([Lessons Learned](wiki/Lessons-Learned.md)) for project background and trade-offs.

## Documentation

- Wiki: https://github.com/sumoward/python-takehome-2/wiki
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security: [SECURITY.md](SECURITY.md)
- Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
