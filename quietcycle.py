#!/usr/bin/env python3
"""A small terminal QuietCycle focus timer with persistent completed-task history.

Run ``python quietcycle.py --task "Write report"`` to start a focus session.
Completed focus sessions are saved to ``~/.quietcycle/history.json`` by
default. Use ``--history`` to review them.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_HISTORY = Path.home() / ".quietcycle" / "history.json"
LEGACY_HISTORY = Path.home() / ".pythonpomodoro" / "history.json"


def timestamp() -> str:
    """Return the current UTC time in an unambiguous ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_history(path: Path) -> list[dict[str, Any]]:
    """Load saved sessions, treating a missing history file as an empty list."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if path != DEFAULT_HISTORY:
            return []
        try:
            data = json.loads(LEGACY_HISTORY.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not read legacy history at {LEGACY_HISTORY}: {exc}") from exc

        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise RuntimeError(f"Legacy history file {LEGACY_HISTORY} has an unexpected format.")
        save_history(path, data)
        return data
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not read history at {path}: {exc}") from exc

    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise RuntimeError(f"History file {path} has an unexpected format.")
    return data


def save_history(path: Path, sessions: list[dict[str, Any]]) -> None:
    """Write history atomically so an interrupted save does not corrupt it."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(sessions, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    except OSError as exc:
        raise RuntimeError(f"Could not save history at {path}: {exc}") from exc


def show_history(path: Path) -> int:
    sessions = load_history(path)
    if not sessions:
        print("No completed focus sessions yet.")
        return 0

    print(f"Completed focus sessions ({len(sessions)}):\n")
    for number, session in enumerate(sessions, start=1):
        task = str(session.get("task", "Untitled task"))
        completed = str(session.get("completed_at", "unknown time"))
        minutes = session.get("duration_minutes", "?")
        print(f"{number:>3}. {task} — {minutes} min — {completed}")
    return 0


def countdown(label: str, minutes: int) -> None:
    """Display a live countdown; update once per second without accumulating drift."""
    duration = minutes * 60
    deadline = time.monotonic() + duration
    print(f"\n{label} — {minutes} minute{'s' if minutes != 1 else ''}. Press Ctrl+C to stop.")
    try:
        while True:
            remaining = max(0, int(deadline - time.monotonic() + 0.999))
            sys.stdout.write(f"\r  {remaining // 60:02d}:{remaining % 60:02d} remaining ")
            sys.stdout.flush()
            if remaining == 0:
                break
            time.sleep(min(1, remaining))
    except KeyboardInterrupt:
        sys.stdout.write("\nTimer stopped. This session was not added to history.\n")
        raise
    print("\r  00:00 — time is up!" + " " * 20)
    print("\a", end="", flush=True)


def positive_minutes(value: str) -> int:
    try:
        minutes = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a whole number of minutes") from exc
    if minutes < 1:
        raise argparse.ArgumentTypeError("must be at least 1 minute")
    return minutes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="A focus timer that remembers completed work sessions."
    )
    parser.add_argument("--task", default="Untitled task", help="what you are working on")
    parser.add_argument(
        "--work-minutes", type=positive_minutes, default=25,
        help="focus-session length (default: 25)",
    )
    parser.add_argument(
        "--short-break", type=positive_minutes, default=5,
        help="short break length (default: 5)",
    )
    parser.add_argument(
        "--long-break", type=positive_minutes, default=15,
        help="long break length (default: 15)",
    )
    parser.add_argument(
        "--cycles", type=positive_minutes, default=1,
        help="number of focus sessions to run (default: 1)",
    )
    parser.add_argument(
        "--history-file", type=Path, default=DEFAULT_HISTORY,
        help=f"history JSON path (default: {DEFAULT_HISTORY})",
    )
    parser.add_argument("--history", action="store_true", help="show completed sessions and exit")
    parser.add_argument("--no-breaks", action="store_true", help="skip breaks between focus sessions")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.history:
            return show_history(args.history_file)

        sessions = load_history(args.history_file)
        task = args.task.strip() or "Untitled task"
        print(f"QuietCycle started. Task: {task}")

        for cycle in range(1, args.cycles + 1):
            started_at = timestamp()
            countdown(f"Focus session {cycle}/{args.cycles}: {task}", args.work_minutes)
            sessions.append({
                "task": task,
                "started_at": started_at,
                "completed_at": timestamp(),
                "duration_minutes": args.work_minutes,
            })
            save_history(args.history_file, sessions)
            print(f"Saved completed session to {args.history_file}")

            if cycle < args.cycles and not args.no_breaks:
                is_long_break = cycle % 4 == 0
                break_minutes = args.long_break if is_long_break else args.short_break
                break_name = "Long break" if is_long_break else "Short break"
                countdown(break_name, break_minutes)

        print("\nAll done. Great work!")
        return 0
    except KeyboardInterrupt:
        return 130
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
