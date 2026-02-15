"""Thinking configuration utilities.

Provides helpers for building ThinkingConfigParam dictionaries
that control Claude's extended thinking behavior.
"""

from __future__ import annotations

from typing import Any, Dict, Literal


def build_thinking_config(
    mode: Literal["enabled", "disabled", "adaptive"] = "enabled",
    budget_tokens: int = 10_000,
) -> Dict[str, Any]:
    """Build a thinking configuration dictionary for the Messages API.

    Args:
        mode: Thinking mode. "enabled" activates thinking with a fixed budget,
            "adaptive" lets the model decide, "disabled" turns thinking off.
        budget_tokens: Token budget for thinking when mode is "enabled".
            Must be >= 1024 and less than max_tokens. Ignored for other modes.

    Returns:
        A ThinkingConfigParam-compatible dictionary.

    Raises:
        ValueError: If budget_tokens is below 1024 when mode is "enabled".

    Examples:
        >>> build_thinking_config("enabled", 5000)
        {'type': 'enabled', 'budget_tokens': 5000}

        >>> build_thinking_config("adaptive")
        {'type': 'adaptive'}

        >>> build_thinking_config("disabled")
        {'type': 'disabled'}
    """
    if mode == "enabled":
        if budget_tokens < 1024:
            raise ValueError(
                f"budget_tokens must be >= 1024 when thinking is enabled, got {budget_tokens}"
            )
        return {"type": "enabled", "budget_tokens": budget_tokens}

    return {"type": mode}
