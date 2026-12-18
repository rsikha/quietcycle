"""Tests for persistent focus history storage."""

import json

from quietcycle.history import DEFAULT_HISTORY, LEGACY_HISTORY, load_history, save_history


def test_load_missing_history(tmp_path):
    assert load_history(tmp_path / "missing.json") == []


def test_save_and_load_history(tmp_path):
    path = tmp_path / "history.json"
    sessions = [{"task": "Write tests", "duration_minutes": 25}]

    save_history(path, sessions)

    assert json.loads(path.read_text(encoding="utf-8")) == sessions
    assert load_history(path) == sessions


def test_load_rejects_invalid_format(tmp_path):
    path = tmp_path / "history.json"
    path.write_text('{"task": "not a list"}', encoding="utf-8")

    try:
        load_history(path)
    except RuntimeError:
        pass
    else:
        raise AssertionError("invalid history format should raise RuntimeError")


def test_load_migrates_legacy_history(tmp_path, monkeypatch):
    legacy = tmp_path / ".pythonpomodoro" / "history.json"
    current = tmp_path / ".quietcycle" / "history.json"
    legacy.parent.mkdir()
    legacy.write_text('[{"task": "Old task", "duration_minutes": 25}]', encoding="utf-8")

    monkeypatch.setattr("quietcycle.history.DEFAULT_HISTORY", current)
    monkeypatch.setattr("quietcycle.history.LEGACY_HISTORY", legacy)

    sessions = load_history(current)

    assert sessions == [{"task": "Old task", "duration_minutes": 25}]
    assert json.loads(current.read_text(encoding="utf-8")) == sessions
