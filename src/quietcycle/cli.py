"""Command-line interface for the QuietCycle focus timer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .history import DEFAULT_HISTORY, load_history, save_history, show_history
from .timer import countdown, timestamp


def positive_minutes(value: str) -> int:
    try:
        minutes = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a whole number of minutes") from exc
    if minutes < 1:
        raise argparse.ArgumentTypeError("must be at least 1 minute")
    return minutes


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="A focus timer that remembers completed work sessions."
    )
    parser.add_argument("--task", default="Untitled task", help="what you are working on")
    parser.add_argument(
        "--work-minutes",
        type=positive_minutes,
        default=25,
        help="focus-session length (default: 25)",
    )
    parser.add_argument(
        "--short-break", type=positive_minutes, default=5, help="short break length (default: 5)"
    )
    parser.add_argument(
        "--long-break", type=positive_minutes, default=15, help="long break length (default: 15)"
    )
    parser.add_argument(
        "--cycles",
        type=positive_minutes,
        default=1,
        help="number of focus sessions to run (default: 1)",
    )
    parser.add_argument(
        "--history-file",
        type=Path,
        default=DEFAULT_HISTORY,
        help=f"history JSON path (default: {DEFAULT_HISTORY})",
    )
    parser.add_argument("--history", action="store_true", help="show completed sessions and exit")
    parser.add_argument(
        "--no-breaks", action="store_true", help="skip breaks between focus sessions"
    )
    return parser.parse_args(args)


def run(args: argparse.Namespace) -> int:
    try:
        if args.history:
            return show_history(args.history_file)

        sessions = load_history(args.history_file)
        task = args.task.strip() or "Untitled task"
        print(f"QuietCycle started. Task: {task}")

        for cycle in range(1, args.cycles + 1):
            started_at = timestamp()
            countdown(f"Focus session {cycle}/{args.cycles}: {task}", args.work_minutes)
            sessions.append(
                {
                    "task": task,
                    "started_at": started_at,
                    "completed_at": timestamp(),
                    "duration_minutes": args.work_minutes,
                }
            )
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


def main() -> int:
    return run(parse_args())
