"""Daily focus-goal helpers."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any


def completed_sessions_today(sessions: list[dict[str, Any]], today: date | None = None) -> int:
    """Count completed sessions whose completion timestamp falls on the local day."""
    today = today or datetime.now().astimezone().date()
    count = 0
    for session in sessions:
        value = session.get("completed_at")
        if not isinstance(value, str):
            continue
        try:
            completed = datetime.fromisoformat(value)
        except ValueError:
            continue
        if completed.tzinfo is None:
            completed = completed.astimezone()
        if completed.astimezone().date() == today:
            count += 1
    return count


def goal_message(completed: int, target: int) -> str:
    """Return encouraging progress text without shaming missed targets."""
    if completed >= target:
        noun = "session" if completed == 1 else "sessions"
        return f"Daily goal reached! You completed {completed} focused {noun}. Great work!"
    remaining = target - completed
    if completed == 0:
        return (
            f"Your day is yours to shape. Start with one focused session; today's goal is {target}."
        )
    return f"Nice progress — {completed} of {target} sessions. {remaining} more to reach your goal."
