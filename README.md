# pythonpomodoro

A simple, polished Python Pomodoro timer with persistent completed-task history.

## Features

- Configurable focus, short-break, and long-break durations
- Multiple Pomodoro cycles
- Persistent JSON history of completed sessions
- Human-readable terminal countdown

## Requirements

- Python 3.9 or newer

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Usage

Start a standard 25-minute session:

```bash
pythonpomodoro --task "Write report"
```

Run one-minute focus sessions for development or demonstration:

```bash
pythonpomodoro --task "Test timer" --work-minutes 1
```

View completed sessions:

```bash
pythonpomodoro --history
```

Alternatively, run the package directly:

```bash
python -m pythonpomodoro --task "Write report"
```

Completed sessions are stored by default at `~/.pythonpomodoro/history.json`.

## Development

Install test and quality tools:

```bash
python -m pip install -e ".[test]"
python -m pytest
python -m ruff check src tests
```

## Project structure

```text
src/pythonpomodoro/
  __init__.py
  __main__.py
  cli.py
  history.py
  timer.py
tests/
pyproject.toml
README.md
```
