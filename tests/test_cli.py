"""Tests for command-line argument validation."""

import pytest

from pythonpomodoro.cli import parse_args, positive_minutes


def test_positive_minutes_accepts_integer():
    assert positive_minutes("25") == 25


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_positive_minutes_rejects_invalid_values(value):
    with pytest.raises(Exception):
        positive_minutes(value)


def test_parse_args_defaults():
    args = parse_args([])
    assert args.task == "Untitled task"
    assert args.work_minutes == 25
    assert args.short_break == 5
    assert args.long_break == 15
