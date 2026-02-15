"""Client factory for Anthropic API access.

Provides a single function to create a configured Anthropic client
with sensible defaults for extended thinking workloads.
"""

from __future__ import annotations

import os
from typing import Optional

import anthropic


def create_client(
    api_key: Optional[str] = None,
    max_retries: int = 2,
    timeout: Optional[float] = None,
) -> anthropic.Anthropic:
    """Create an Anthropic client configured for extended thinking.

    Args:
        api_key: API key. Reads from ANTHROPIC_API_KEY env var if not provided.
        max_retries: Maximum number of retries for failed requests.
        timeout: Request timeout in seconds. Extended thinking requests can be
            slow, so a higher timeout may be appropriate.

    Returns:
        A configured Anthropic client instance.

    Raises:
        anthropic.AuthenticationError: If no API key is found.
    """
    kwargs: dict = {"max_retries": max_retries}

    if api_key:
        kwargs["api_key"] = api_key
    if timeout is not None:
        kwargs["timeout"] = timeout

    return anthropic.Anthropic(**kwargs)
