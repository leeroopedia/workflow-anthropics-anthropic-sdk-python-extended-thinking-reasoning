"""Response processing utilities for extended thinking.

Provides functions to separate thinking blocks from text blocks
in Claude's message responses.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List


@dataclass
class SeparatedContent:
    """Container for separated thinking and response content blocks.

    Attributes:
        thinking_blocks: ThinkingBlock objects from the response.
        text_blocks: TextBlock objects containing the final response.
        redacted_blocks: RedactedThinkingBlock objects (safety-filtered thinking).
        other_blocks: Any other content block types (e.g., tool use).
    """

    thinking_blocks: List[Any] = field(default_factory=list)
    text_blocks: List[Any] = field(default_factory=list)
    redacted_blocks: List[Any] = field(default_factory=list)
    other_blocks: List[Any] = field(default_factory=list)


def separate_content_blocks(content: List[Any]) -> SeparatedContent:
    """Separate message content blocks by type.

    Iterates through the content blocks in a Message response and groups
    them into thinking, text, redacted thinking, and other categories.

    Args:
        content: List of content blocks from Message.content.

    Returns:
        A SeparatedContent instance with blocks grouped by type.

    Examples:
        >>> # After getting a response with thinking enabled:
        >>> result = separate_content_blocks(response.content)
        >>> for block in result.thinking_blocks:
        ...     print(f"Thinking: {block.thinking[:100]}...")
        >>> for block in result.text_blocks:
        ...     print(f"Response: {block.text}")
    """
    separated = SeparatedContent()

    for block in content:
        block_type = getattr(block, "type", None)
        if block_type == "thinking":
            separated.thinking_blocks.append(block)
        elif block_type == "text":
            separated.text_blocks.append(block)
        elif block_type == "redacted_thinking":
            separated.redacted_blocks.append(block)
        else:
            separated.other_blocks.append(block)

    return separated


def extract_thinking_text(content: List[Any]) -> str:
    """Extract concatenated thinking text from content blocks.

    Args:
        content: List of content blocks from Message.content.

    Returns:
        Concatenated thinking text from all ThinkingBlock objects.
    """
    parts = []
    for block in content:
        if getattr(block, "type", None) == "thinking":
            parts.append(block.thinking)
    return "\n".join(parts)


def extract_response_text(content: List[Any]) -> str:
    """Extract concatenated response text from content blocks.

    Args:
        content: List of content blocks from Message.content.

    Returns:
        Concatenated text from all TextBlock objects.
    """
    parts = []
    for block in content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "\n".join(parts)
