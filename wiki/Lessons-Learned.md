---
title: "Lessons Learned — Ethyca Python Take-Home (Tic-Tac-Toe REST API)"
company: ethyca
repo: sumoward/python-takehome-2
upstream: ethyca/python-takehome-2
role: "Open Source Engineer (Python)"
languages:
  - Python
  - HTML
  - JavaScript
stack:
  - FastAPI
  - Uvicorn
  - Jinja2
  - uv
  - Ruff
  - Pytest
challenge_type: backend-rest-api
updated: 2026-12-13
tags:
  - coding-test
  - lessons-learned
  - ai
  - ethyca
---

# Lessons Learned — Tic-Tac-Toe REST API (`python-takehome-2`)

## What We Learned About AI

- **AI eagerly expands "Surprise us!" prompts — human discipline is needed to keep docs and code grounded.** When given an open-ended prompt ("sprinkle that extra bit of gee-whizz"), AI happily generates Minimax opponents, cheat endpoints, ASCII boards, and dozens of markdown files. A later refresh pass was needed to trim stale claims, separate historical notes (`PROJECT_README.md`) from the concise operational `README.md`, and state limitations honestly (process-local memory, single-worker loopback demo, no auth).
- **Lockfiles and CI are essential guardrails against AI-era dependency drift.** Earlier unpinned `requirements.txt` installs pulled Starlette 1.x, which broke the legacy `templates.TemplateResponse("index.html", {"request": request})` call signature and caused `GET /` to return HTTP 500. Migrating to `pyproject.toml` + `uv.lock` with CI testing Python 3.13 and 3.14 eliminated "works on my machine" drift.
- **Automated coverage floors keep AI refactors honest.** Running `ruff check`, `ruff format --check`, and `pytest --cov-fail-under=85` catches subtle regressions immediately instead of relying on manual spot checks.

## What We Learned About the Languages & Stack

- **FastAPI + OpenAPI (`/docs`, `/redoc`) is a superpower for REST take-homes.** Reviewers can exercise `POST /api/games` and `POST /api/games/{id}/moves` interactively in Swagger UI seconds after startup without needing a custom client.
- **Python version & dependency pinning matter more than ever.** Requiring Python 3.13+ while many Linux environments still default to 3.10–3.12 creates instant onboarding friction unless paired with `uv sync --locked --python 3.13`, which provisions the exact interpreter and locked dependency graph automatically.
- **FastAPI / Starlette signature changes bite subtly.** Moving between Starlette 0.x and 1.x changed `TemplateResponse` argument ordering (`request` first vs. `name` first) — a reminder that thin framework wrappers still inherit breaking changes from upstream ASGI layers.

## The Nature of These Coding Tests

- **Simple problem statements test engineering hygiene, not algorithmic novelty.** Tic-Tac-Toe is a solved 3x3 game; Ethyca even states random computer moves are fine. What differentiates submissions is clean API design (`POST /api/games`, `POST /api/games/{id}/moves`, chronological move/game queries), input validation (`x`/`y` bounds, occupied squares, finished games), clear error responses, and testability.
- **Honest scoping beats faux-production claims.** Explicitly documenting that game state is in-memory, process-local, and unauthenticated (rather than pretending a 3-hour take-home is production-ready) demonstrates mature engineering judgment for the debrief interview.
- **Documentation rot happens fast if you write too much.** Maintaining a single authoritative `README.md` alongside archived historical notes (`PROJECT_README.md`) keeps the entry point crisp while preserving context.

## Key Takeaways for Future Challenges

1. Lock dependencies from day one (`uv.lock` / `package-lock.json`) and wire up CI early.
2. Treat "Surprise us!" as an invitation for 1–2 thoughtful, well-tested touches — not unbounded scope creep.
3. Keep the root `README.md` short, accurate, and directly runnable; archive verbose design diaries separately.
