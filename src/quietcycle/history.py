"""Persistent storage for completed focus sessions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_HISTORY = Path.home() / ".quietcycle" / "history.json"
LEGACY_HISTORY = Path.home() / ".pythonpomodoro" / "history.json"


def load_history(path: Path) -> list[dict[str, Any]]:
    """Load sessions, returning an empty list when the file does not exist."""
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
    """Write history atomically to avoid corrupting the file on interruption."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(sessions, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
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
