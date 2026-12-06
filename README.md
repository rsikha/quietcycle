# pythonpomodoro

A simple, polished Python Pomodoro timer with persistent completed-task history.

## Features

- Configurable focus, short-break, and long-break durations in the terminal app
- Multiple Pomodoro cycles
- Persistent JSON history of completed sessions
- Desktop GUI with a configurable daily focus goal and progress indicator
- Encouraging feedback as you work toward and reach your goal

## Requirements

- Python 3.9 or newer
- Tkinter for the desktop GUI (usually included with Python; some Linux distributions package it separately)

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Usage

Start the desktop app:

```bash
pythonpomodoro-gui
```

The GUI starts with an eight-session daily focus goal (four hours of focused time at 25 minutes per session). Adjust the target using the control next to “Today's focus goal.” It counts completed sessions for the current local day and celebrates when the target is reached. The goal is a flexible guide, not a measure of your worth; adjust it to fit your day.

Start a standard terminal session:

```bash
pythonpomodoro --task "Write report"
```

Run one-minute sessions in the terminal for development or demonstration:

```bash
pythonpomodoro --task "Test timer" --work-minutes 1
```

View completed sessions:

```bash
pythonpomodoro --history
```

Alternatively, run either interface as a module:

```bash
python -m pythonpomodoro --task "Write report"
python -m pythonpomodoro.gui
```

Completed sessions are stored by default at `~/.pythonpomodoro/history.json`.

## Development

Install test and quality tools:

```bash
python -m pip install -e ".[test]"
python -m pytest
python -m ruff check src tests
```
