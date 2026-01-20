# Acceptance Criteria

## Core Functionality

### ✓ Checklist

#### Game Creation
- [ ] POST /games endpoint creates a new game
- [ ] Returns unique game ID (UUID format)
- [ ] Initializes empty 3×3 board (all cells ".")
- [ ] Sets initial status as "in_progress"
- [ ] Returns 201 Created status code

#### Making Moves
- [ ] POST /games/{game_id}/moves accepts move coordinates
- [ ] Validates x and y are in range 0-2
- [ ] Validates position is not already occupied
- [ ] Validates game is still in progress (not won/drawn)
- [ ] Applies player move to board (always "X")
- [ ] Computer automatically makes counter-move (always "O")
- [ ] Returns updated board state after both moves
- [ ] Returns 400 Bad Request for invalid moves
- [ ] Returns 404 Not Found for non-existent game

#### Win Detection
- [ ] Detects horizontal three-in-a-row
- [ ] Detects vertical three-in-a-row
- [ ] Detects diagonal three-in-a-row (both directions)
- [ ] Updates game status to "won_x" or "won_o"
- [ ] Prevents moves after game is won

#### Draw Detection
- [ ] Detects when board is full with no winner
- [ ] Updates game status to "draw"
- [ ] Prevents moves after game is drawn

#### Move History
- [ ] GET /games/{game_id}/moves returns all moves
- [ ] Moves are chronologically ordered
- [ ] Each move includes: player, x, y, move_number, timestamp
- [ ] Returns 404 for non-existent game

#### Game Listing
- [ ] GET /games returns all games
- [ ] Games are chronologically ordered
- [ ] Each game includes: id, status, board, created_at
- [ ] Returns empty list if no games exist

#### Computer AI
- [ ] Computer selects only empty positions
- [ ] Computer move is random (not predictable)
- [ ] Computer doesn't crash on full board edge cases

## API Documentation

- [ ] Swagger UI accessible at /docs
- [ ] ReDoc accessible at /redoc
- [ ] All endpoints documented with descriptions
- [ ] Request/response schemas defined
- [ ] Example requests/responses provided
- [ ] Error responses documented

## Testing

### Unit Tests
- [ ] Test board initialization
- [ ] Test win detection (all 8 possible win conditions)
- [ ] Test draw detection
- [ ] Test move validation
- [ ] Test computer move generation
- [ ] Test invalid coordinate handling
- [ ] Test occupied position handling

### Integration Tests
- [ ] Test complete game flow (create → moves → win)
- [ ] Test game creation endpoint
- [ ] Test move endpoint with valid moves
- [ ] Test move endpoint with invalid moves
- [ ] Test move history endpoint
- [ ] Test game listing endpoint
- [ ] Test 404 errors for non-existent games
- [ ] Test 400 errors for invalid moves

### Test Configuration
- [ ] Tests run with pytest
- [ ] Parallel test execution configured (pytest-xdist)
- [ ] Test coverage report generated
- [ ] All tests pass consistently
- [ ] Fast test execution (<5 seconds for full suite)

## Code Quality

### Linting & Formatting
- [ ] Ruff configured in pyproject.toml
- [ ] All code passes ruff checks
- [ ] Pre-commit hooks configured
- [ ] Pre-commit hooks include ruff linting
- [ ] Pre-commit hooks include ruff formatting
- [ ] All commits pass pre-commit checks

### Code Organization
- [ ] Clear separation of concerns
- [ ] Game logic separate from API layer
- [ ] Storage layer abstraction
- [ ] Type hints used throughout
- [ ] Docstrings for public functions
- [ ] No code duplication

### Best Practices
- [ ] Proper error handling
- [ ] Input validation
- [ ] Meaningful variable names
- [ ] Consistent code style
- [ ] No hardcoded magic numbers
- [ ] Async/await used properly

## Documentation

### Project Documentation
- [ ] docs/README.md with problem analysis
- [ ] docs/acceptance_criteria.md (this file)
- [ ] docs/diary.md with work log
- [ ] prompts/01_initial_prompt.md

### README.md
- [ ] How to install dependencies
- [ ] How to run the application
- [ ] How to run tests
- [ ] How to access API documentation
- [ ] Example API usage
- [ ] Time spent on project
- [ ] Assumptions made
- [ ] Trade-offs made
- [ ] Special features added

## Extra Features (Optional)

- [ ] ASCII art board visualization in responses
- [ ] Game statistics endpoint
- [ ] SQLite persistence (optional)
- [ ] Dash web UI (stretch goal)
- [ ] Undo move functionality
- [ ] Multiple difficulty levels
- [ ] Game replay endpoint

## Performance

- [ ] API responds within 100ms for typical requests
- [ ] Handles concurrent requests properly
- [ ] No memory leaks in long-running sessions
- [ ] Computer move generation is instant (<10ms)

## Security

- [ ] No SQL injection vulnerabilities (if using DB)
- [ ] Input validation prevents malformed requests
- [ ] No sensitive data exposure
- [ ] CORS configured appropriately
- [ ] No hardcoded secrets

## Deployment Readiness

- [ ] requirements.txt is complete and accurate
- [ ] Application can be started with single command
- [ ] No manual configuration required
- [ ] Works on fresh Python environment
- [ ] Dependencies pinned to compatible versions

## Definition of Done

A feature is considered complete when:
1. Implementation is finished
2. Unit tests written and passing
3. Integration tests written and passing
4. Code passes ruff checks
5. Code is documented
6. Feature is tested manually
7. Committed with pre-commit hooks passing

## Testing the Acceptance Criteria

Run this checklist before final submission:

```bash
# Install dependencies
pip install -r requirements.txt

# Run linting
ruff check .
ruff format --check .

# Run tests with coverage
pytest -v --cov=src --cov-report=term-missing

# Run tests in parallel
pytest -n auto

# Start the application
uvicorn src.main:app --reload

# Access Swagger docs
# Open browser to http://localhost:8000/docs

# Test API manually
# Create game: POST /games
# Make move: POST /games/{id}/moves with {"x": 1, "y": 1}
# List moves: GET /games/{id}/moves
# List games: GET /games
```

## Success Metrics

- [ ] All core endpoints functional
- [ ] Test coverage > 90%
- [ ] All tests passing
- [ ] No linting errors
- [ ] Documentation complete
- [ ] Project can be run by reviewer in <5 minutes
- [ ] Code is clean and professional
- [ ] At least one "gee-whizz" feature implemented
