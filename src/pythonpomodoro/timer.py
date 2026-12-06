"""Pomodoro timing utilities."""

from __future__ import annotations

import sys
import time
from datetime import datetime, timezone


def timestamp() -> str:
    """Return the current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def countdown(label: str, minutes: int) -> None:
    """Display a live countdown without accumulating timing drift."""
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
