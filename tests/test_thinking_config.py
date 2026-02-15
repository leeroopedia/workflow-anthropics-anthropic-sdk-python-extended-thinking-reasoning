"""Tests for thinking configuration utilities."""

import pytest
from src.thinking.config import build_thinking_config


def test_enabled_config():
    config = build_thinking_config("enabled", 5000)
    assert config == {"type": "enabled", "budget_tokens": 5000}


def test_enabled_config_default_budget():
    config = build_thinking_config("enabled")
    assert config["type"] == "enabled"
    assert config["budget_tokens"] == 10_000


def test_disabled_config():
    config = build_thinking_config("disabled")
    assert config == {"type": "disabled"}


def test_adaptive_config():
    config = build_thinking_config("adaptive")
    assert config == {"type": "adaptive"}


def test_enabled_budget_too_low():
    with pytest.raises(ValueError, match="budget_tokens must be >= 1024"):
        build_thinking_config("enabled", 500)


def test_enabled_minimum_budget():
    config = build_thinking_config("enabled", 1024)
    assert config == {"type": "enabled", "budget_tokens": 1024}
