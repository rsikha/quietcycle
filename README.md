# QuietCycle

A simple, polished Python focus timer with persistent completed-task history.

## Features

- Configurable focus, short-break, and long-break durations in the terminal app
- Multiple focus cycles
- Persistent JSON history of completed sessions
- Desktop GUI with a configurable daily focus goal and progress indicator
- Encouraging feedback as you work toward and reach your goal

## GUI Preview

![QuietCycle desktop app showing the focus timer and daily goal progress](screenshots/main_gui.png)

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
quietcycle-gui
```

The GUI starts with an eight-session daily focus goal (four hours of focused time at 25 minutes per session). Adjust the target using the control next to “Today's focus goal.” It counts completed sessions for the current local day and celebrates when the target is reached. The goal is a flexible guide, not a measure of your worth; adjust it to fit your day.

Start a standard terminal session:

```bash
quietcycle --task "Write report"
```

Run one-minute sessions in the terminal for development or demonstration:

```bash
quietcycle --task "Test timer" --work-minutes 1
```

View completed sessions:

```bash
quietcycle --history
```

Alternatively, run either interface as a module:

```bash
python -m quietcycle --task "Write report"
python -m quietcycle.gui
```

Completed sessions are stored by default at `~/.quietcycle/history.json`.

## Development

Install test and quality tools:

```bash
python -m pip install -e ".[test]"
python -m pytest
python -m ruff check src tests
```
