# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a FastAPI project with tmux integration. The project is in its initial state.

## Common Development Commands

### Setup and Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows

# Install dependencies (once requirements.txt or pyproject.toml exists)
pip install -r requirements.txt
# or
pip install -e .
```

### Running the Application
```bash
# Run FastAPI development server (once main.py or app.py exists)
uvicorn main:app --reload
# or
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Testing
```bash
# Run tests (once test framework is set up)
pytest
# or
python -m pytest

# Run specific test file
pytest tests/test_specific.py

# Run with coverage
pytest --cov=app tests/
```

### Code Quality
```bash
# Format code with black (if used)
black .

# Lint with ruff (if used)
ruff check .
ruff check --fix .

# Type checking with mypy (if used)
mypy .
```

## Architecture Notes

Since this is a new project, the architecture will likely follow standard FastAPI patterns:

- **API Structure**: FastAPI endpoints will likely be organized in routers
- **Tmux Integration**: The project will include functionality to interact with tmux sessions, windows, and panes
- **Async Support**: FastAPI supports async operations which will be useful for tmux command execution

## Development Considerations

- FastAPI automatically generates OpenAPI documentation at `/docs`
- Tmux commands will likely need subprocess execution or a tmux library
- Consider using pydantic for data validation and serialization
- Environment variables should be managed through `.env` files

## Documentation

Research documentation and technical notes should be stored in `.vibe/docs/`. This directory contains:
- `tmux-research.md` - tmux automation and control research
- `fastapi-research.md` - FastAPI patterns for subprocess management
- `docker-research.md` - Docker setup for multi-process containers
- `devcontainer-research.md` - Development container configuration

When adding new research or documentation, create appropriately named markdown files in this directory.