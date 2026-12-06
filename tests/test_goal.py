"""Tests for daily focus goal calculations and messaging."""

from datetime import date

from pythonpomodoro.goal import completed_sessions_today, goal_message


def test_counts_only_sessions_completed_on_requested_local_date():
    sessions = [
        {"completed_at": "2026-12-06T09:00:00+00:00"},
        {"completed_at": "2026-12-05T09:00:00+00:00"},
        {"completed_at": "not a timestamp"},
        {},
    ]

    assert completed_sessions_today(sessions, date(2026, 12, 6)) == 1


def test_goal_message_encourages_progress_and_completion():
    assert "Start with one" in goal_message(0, 8)
    assert "2 more" in goal_message(6, 8)
    assert "goal reached" in goal_message(8, 8)
    assert "goal reached" in goal_message(10, 8)
