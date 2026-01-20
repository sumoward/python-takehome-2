# Claude Development Standards & Best Practices

**Version**: 1.0
**Last Updated**: 2026-01-07
**Purpose**: Standardized development practices for consistent, high-quality code delivery

---

## Table of Contents

1. [Project Setup Standards](#1-project-setup-standards)
2. [Documentation Requirements](#2-documentation-requirements)
3. [Code Quality Standards](#3-code-quality-standards)
4. [Testing Standards](#4-testing-standards)
5. [Pre-commit Hooks Configuration](#5-pre-commit-hooks-configuration)
6. [Logging Standards](#6-logging-standards)
7. [Performance Standards](#7-performance-standards)
8. [Git Workflow](#8-git-workflow)
9. [Project Structure](#9-project-structure)
10. [Checklist](#10-final-checklist)

---

## 1. Project Setup Standards

### 1.1 Initial Setup

Every project must include:

```bash
# Required files
├── README.md                    # Original requirements
├── PROJECT_README.md            # User guide and quick start
├── CLAUDE_STANDARDS.md          # This file
├── requirements.txt             # Python dependencies
├── pyproject.toml               # Project configuration
├── .pre-commit-config.yaml      # Pre-commit hooks
├── .gitignore                   # Git ignore rules
└── docs/
    ├── README.md                # Technical analysis
    ├── acceptance_criteria.md   # Requirements checklist
    ├── diary.md                 # Work log
    ├── PROJECT_STATUS.md        # Current status
    └── FINAL_EVALUATION.md      # Final assessment
```

### 1.2 Python Configuration

**pyproject.toml** must include:

```toml
[tool.ruff]
target-version = "py313"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "B", "C4"]
ignore = ["E501"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = [
    "--cov=src",
    "--cov-report=html",
    "--cov-report=term-missing",
    "-v"
]

[tool.coverage.run]
source = ["src"]
omit = ["*/tests/*", "*/test_*.py"]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
]
```

---

## 2. Documentation Requirements

### 2.1 Essential Documentation

Every project MUST have:

1. **README.md** - Original project requirements
2. **PROJECT_README.md** - User-facing documentation with:
   - Documentation index (links to all docs)
   - Features list
   - Quick start guide
   - Installation instructions
   - Usage examples
   - API documentation
   - Testing guide

3. **docs/README.md** - Technical analysis including:
   - Problem analysis
   - Architecture decisions
   - Technology stack choices
   - Trade-offs made

4. **docs/acceptance_criteria.md** - Detailed checklist:
   - Core functionality requirements
   - Testing requirements
   - Code quality standards
   - Documentation requirements
   - Definition of done

5. **docs/diary.md** - Development work log:
   - Timeline with phases
   - Tasks completed per phase
   - Technical decisions made
   - Time breakdown
   - Final project status

6. **docs/PROJECT_STATUS.md** - Current project status:
   - Requirements status
   - Test coverage metrics
   - Quality gates status
   - Deployment readiness

7. **docs/FINAL_EVALUATION.md** - Comprehensive evaluation:
   - Complete assessment
   - Scoring breakdown
   - Strengths and achievements
   - Final grade

### 2.2 Documentation Index

**PROJECT_README.md** must include a documentation index at the top:

```markdown
## 📚 Documentation Index

### Essential Documentation
- **[PROJECT_README.md](PROJECT_README.md)** (this file)
- **[README.md](README.md)** - Original requirements
- **[CLAUDE_STANDARDS.md](CLAUDE_STANDARDS.md)** - Standards

### Technical Documentation
- **[docs/README.md](docs/README.md)** - Technical analysis
- **[docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)** - Status
- **[docs/FINAL_EVALUATION.md](docs/FINAL_EVALUATION.md)** - Evaluation

### Guides & Analysis
- Add project-specific guides here
```

### 2.3 Code Documentation

- **Type hints**: 100% coverage required
- **Docstrings**: All public functions and classes
- **Comments**: For complex logic only
- **Format**: Google-style docstrings

```python
def example_function(param: str, value: int) -> dict[str, Any]:
    """
    Brief description of what the function does.

    Args:
        param: Description of param
        value: Description of value

    Returns:
        Description of return value

    Raises:
        ValueError: Description of when this is raised
    """
    pass
```

---

## 3. Code Quality Standards

### 3.1 Linting & Formatting

**Required**: Ruff for both linting and formatting

```bash
# Install
pip install ruff

# Check code
ruff check src/ tests/

# Format code
ruff format src/ tests/

# Fix auto-fixable issues
ruff check --fix src/ tests/
```

**Configuration** in `pyproject.toml`:
- Target version: py39 minimum
- Line length: 100 characters
- Selected rules: E, F, I, N, W, B, C4

### 3.2 Type Hints

**Required**: 100% type hint coverage

```python
from typing import Optional

# Use Optional for nullable types (Python 3.13 compatible)
def get_user(user_id: int) -> Optional[User]:
    pass

# Use Union for multiple types (Python 3.13 native union syntax)
def process(value: str | int) -> str:
    pass
```

### 3.3 Code Organization

**Principles**:
- Separation of concerns
- Single responsibility
- DRY (Don't Repeat Yourself)
- Clear naming conventions
- Async/await for I/O operations

**Structure**:
```
src/
├── __init__.py
├── main.py              # Entry point
├── models.py            # Data models
├── storage.py           # Data layer
└── api/
    ├── __init__.py
    ├── module1.py       # API endpoints
    └── module2.py
```

---

## 4. Testing Standards

### 4.1 Coverage Requirements

**Minimum Coverage**: 85%
**Target Coverage**: 90%+

```bash
# Run tests with coverage
pytest --cov=src --cov-report=html --cov-report=term-missing

# Generate HTML report
open htmlcov/index.html
```

### 4.2 Test Structure

```python
# tests/test_module.py

class TestFeatureName:
    """Tests for specific feature."""

    def test_happy_path(self, client):
        """Test normal operation."""
        # Arrange
        data = {"key": "value"}

        # Act
        response = client.post("/endpoint", json=data)

        # Assert
        assert response.status_code == 200
        assert "expected" in response.json()

    def test_error_case(self, client):
        """Test error handling."""
        response = client.post("/endpoint", json={})
        assert response.status_code == 400
```

### 4.3 Test Categories

Every project should include:

1. **Unit Tests** - Individual functions/methods
2. **Integration Tests** - API endpoints, full flows
3. **Edge Case Tests** - Boundary conditions
4. **Error Handling Tests** - Invalid inputs, exceptions

### 4.4 Test Execution

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run in parallel
pytest -n auto

# Run specific test file
pytest tests/test_api.py

# Run specific test
pytest tests/test_api.py::test_create_game

# Verbose output
pytest -v

# Stop on first failure
pytest -x
```

### 4.5 Performance Targets

- Total test execution: <5 seconds (target: <3 seconds)
- Individual tests: <100ms (target: <50ms)
- Use parallel execution for large test suites

---

## 5. Pre-commit Hooks Configuration

### 5.1 Required Hooks

**`.pre-commit-config.yaml`**:

```yaml
repos:
  # Ruff linting and formatting
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.15
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  # Standard checks
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: check-merge-conflict
      - id: detect-private-key

  # Coverage check (CRITICAL)
  - repo: local
    hooks:
      - id: pytest-coverage
        name: pytest with coverage check (85%)
        entry: pytest
        args: [--cov=src, --cov-fail-under=85, --cov-report=term-missing:skip-covered, -q]
        language: system
        pass_filenames: false
        always_run: true
```

### 5.2 Installation

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually on all files
pre-commit run --all-files

# Update hooks to latest versions
pre-commit autoupdate
```

### 5.3 Coverage Threshold

- **Minimum**: 85%
- **Target**: 90%+
- **Enforced**: Yes (pre-commit will fail if below threshold)

---

## 6. Logging Standards

### 6.1 Configuration

**Required** in main application file:

```python
import logging
import sys
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('application.log')
    ]
)

logger = logging.getLogger(__name__)
```

### 6.2 Logging Middleware (FastAPI)

```python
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
```

### 6.3 Startup/Shutdown Events

```python
@app.on_event("startup")
async def startup_event():
    """Log application startup."""
    logger.info("=" * 50)
    logger.info("Application Starting Up")
    logger.info(f"Version: {app.version}")
    logger.info("=" * 50)

@app.on_event("shutdown")
async def shutdown_event():
    """Log application shutdown with statistics."""
    logger.info("=" * 50)
    logger.info("Application Shutting Down")
    # Log relevant metrics
    logger.info("=" * 50)
```

### 6.4 Logging Levels

- **DEBUG**: Detailed diagnostic information
- **INFO**: General informational messages (requests, operations)
- **WARNING**: Warning messages (deprecated features, invalid inputs)
- **ERROR**: Error messages (exceptions, failures)
- **CRITICAL**: Critical issues (system failures)

### 6.5 What to Log

**Always log**:
- Application startup/shutdown
- HTTP requests (method, path, status, duration)
- Important business operations
- Errors and exceptions
- Warning conditions

**Never log**:
- Passwords or secrets
- Personal identifiable information (PII)
- Credit card numbers
- API keys

---

## 7. Performance Standards

### 7.1 API Response Times

| Operation | Target | Maximum |
|-----------|--------|---------|
| Simple GET | <20ms | <50ms |
| POST with logic | <50ms | <100ms |
| Complex queries | <100ms | <200ms |

### 7.2 Test Execution

- **Unit tests**: <50ms each
- **Integration tests**: <100ms each
- **Full test suite**: <5 seconds (target: <3 seconds)

### 7.3 Optimization Techniques

1. **Use async/await** for I/O operations
2. **Index database queries** appropriately
3. **Cache expensive computations**
4. **Use connection pooling**
5. **Profile before optimizing**
6. **Batch operations** when possible

### 7.4 Monitoring

```python
import time

def log_performance(func):
    """Decorator to log function execution time."""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start
        if duration > 0.1:  # Log if > 100ms
            logger.warning(f"{func.__name__} took {duration:.3f}s")
        return result
    return wrapper
```

---

## 8. Git Workflow

### 8.1 Commit Standards

**Format**:
```
<type>: <short description>

<detailed description>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Maintenance tasks

**Examples**:
```bash
feat: add scoreboard tracking system

Implements comprehensive scoreboard with wins, losses, draws tracking.
Includes API endpoint and UI display.

feat: implement cheat system with hint and undo

Adds three cheat types: hint (AI suggestions), undo (reverse moves),
and god mode (never lose).

fix: correct win detection for diagonal patterns

Previously missed edge case where diagonal wins weren't detected
when starting from top-right corner.

docs: add comprehensive best play scenarios guide

Includes 7 complete game examples with API calls and strategy tips.

test: add tests for scoreboard and cheat features

Adds 14 new tests covering all cheat types and scoreboard calculations.
All tests passing with 86% coverage maintained.
```

### 8.2 Commit Hook Requirements

All commits must pass:
- Linting (Ruff)
- Formatting (Ruff)
- Tests (pytest with coverage)
- Coverage threshold (85%+)

### 8.3 Branch Strategy

```
main        - Production-ready code
develop     - Integration branch
feature/*   - New features
fix/*       - Bug fixes
docs/*      - Documentation updates
```

---

## 9. Project Structure

### 9.1 Standard Layout

```
project-name/
├── .gitignore
├── .pre-commit-config.yaml
├── README.md
├── PROJECT_README.md
├── CLAUDE_STANDARDS.md
├── pyproject.toml
├── requirements.txt
├── docs/
│   ├── README.md
│   ├── acceptance_criteria.md
│   ├── diary.md
│   ├── PROJECT_STATUS.md
│   └── FINAL_EVALUATION.md
├── prompts/
│   └── 01_initial_prompt.md
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   └── api/
│       ├── __init__.py
│       └── endpoints.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_*.py
├── static/          # Optional: static files
│   └── css/
└── templates/       # Optional: HTML templates
```

### 9.2 File Organization

**src/**:
- Entry point (`main.py`)
- Data models (`models.py`)
- Business logic (separate modules)
- API layer (`api/`)
- Storage layer (`storage.py`)

**tests/**:
- Mirror src/ structure
- Fixtures in `conftest.py`
- Test files named `test_*.py`

**docs/**:
- All documentation files
- Keep technical docs separate from user docs

---

## 10. Final Checklist

### 10.1 Before Starting

- [ ] Create project structure
- [ ] Set up virtual environment
- [ ] Install dependencies
- [ ] Configure pyproject.toml
- [ ] Set up pre-commit hooks
- [ ] Create documentation templates
- [ ] Initialize git repository

### 10.2 During Development

- [ ] Write tests alongside code
- [ ] Maintain >85% coverage
- [ ] Add logging for key operations
- [ ] Update docs/diary.md regularly
- [ ] Commit frequently with descriptive messages
- [ ] Run pre-commit hooks on each commit
- [ ] Monitor performance metrics

### 10.3 Before Completion

**Documentation**:
- [ ] Update all documentation files
- [ ] Create/update PROJECT_README.md with doc index
- [ ] Complete docs/diary.md with all phases
- [ ] Create docs/PROJECT_STATUS.md
- [ ] Create docs/FINAL_EVALUATION.md
- [ ] Verify all doc links work

**Testing**:
- [ ] All tests passing (100%)
- [ ] Coverage >85%
- [ ] No flaky tests
- [ ] Test execution <5 seconds
- [ ] Pre-commit hooks passing

**Code Quality**:
- [ ] All files pass Ruff checks
- [ ] All files formatted with Ruff
- [ ] 100% type hint coverage
- [ ] All public functions documented
- [ ] No TODO comments remaining

**Logging**:
- [ ] Logging configured
- [ ] Request/response logging active
- [ ] Startup/shutdown events logged
- [ ] Error tracking implemented

**Performance**:
- [ ] API responses <100ms
- [ ] Tests run <5 seconds
- [ ] No memory leaks
- [ ] Efficient algorithms used

### 10.4 Final Review

Run this checklist:

```bash
# 1. All tests pass with coverage
pytest --cov=src --cov-report=term-missing
# Verify: 70+ tests, 85%+ coverage

# 2. Linting passes
ruff check src/ tests/
# Verify: No errors

# 3. Formatting is correct
ruff format --check src/ tests/
# Verify: No changes needed

# 4. Pre-commit hooks pass
pre-commit run --all-files
# Verify: All hooks pass

# 5. Application starts
uvicorn src.main:app
# Verify: Starts without errors

# 6. Documentation complete
ls docs/
# Verify: All required docs present

# 7. Logging works
# Start app and make request
# Verify: Logs appear in console and file
```

---

## 11. Quick Reference

### Commands

```bash
# Setup
pip install -r requirements.txt
pre-commit install

# Development
uvicorn src.main:app --reload
pytest -v
ruff check --fix src/
ruff format src/

# Testing
pytest --cov=src --cov-report=html
pytest -n auto  # parallel
pytest -x  # stop on first failure

# Quality
pre-commit run --all-files
ruff check src/ tests/
pytest --cov=src --cov-fail-under=85
```

### Key Metrics

- **Coverage**: Minimum 85%, Target 90%+
- **Test Pass Rate**: 100%
- **API Response**: <100ms
- **Test Execution**: <5 seconds
- **Type Hints**: 100%
- **Docstrings**: 100% for public functions

### Documentation Files

1. README.md - Original requirements
2. PROJECT_README.md - User guide + doc index
3. CLAUDE_STANDARDS.md - This file
4. docs/README.md - Technical analysis
5. docs/acceptance_criteria.md - Requirements
6. docs/diary.md - Work log
7. docs/PROJECT_STATUS.md - Current status
8. docs/FINAL_EVALUATION.md - Final assessment

---

## 12. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-07 | Initial standards document |

---

## 13. Contact & Support

For questions about these standards or suggestions for improvements, please update this document and submit a pull request.

**Maintained by**: Development Team
**Last Review**: 2026-01-07
**Next Review**: As needed for new projects

---

*This document represents the development standards and best practices established for producing high-quality, production-ready code. Following these guidelines ensures consistency, maintainability, and professional quality across all projects.*
