"""Multi-turn conversation management with extended thinking.

Handles the conversion of thinking response blocks into message params
for maintaining thinking context across conversation turns.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def message_to_assistant_param(message: Any) -> Dict[str, Any]:
    """Convert a Message response into an assistant MessageParam.

    Preserves all content blocks including ThinkingBlock and
    RedactedThinkingBlock entries, which are required for multi-turn
    thinking conversations.

    Args:
        message: A Message object from the API response.

    Returns:
        A MessageParam dictionary with role "assistant" and all content
        blocks converted to their param equivalents.

    Examples:
        >>> param = message_to_assistant_param(response)
        >>> # param == {"role": "assistant", "content": [...]}
    """
    content_params: List[Dict[str, Any]] = []

    for block in message.content:
        block_type = getattr(block, "type", None)

        if block_type == "thinking":
            content_params.append({
                "type": "thinking",
                "thinking": block.thinking,
                "signature": block.signature,
            })
        elif block_type == "redacted_thinking":
            content_params.append({
                "type": "redacted_thinking",
                "data": block.data,
            })
        elif block_type == "text":
            content_params.append({
                "type": "text",
                "text": block.text,
            })
        else:
            logger.debug("Skipping unknown block type: %s", block_type)

    return {"role": "assistant", "content": content_params}


def build_conversation_messages(
    history: List[Dict[str, Any]],
    new_user_message: str,
) -> List[Dict[str, Any]]:
    """Build the messages list for a multi-turn conversation.

    Appends a new user message to the existing conversation history.

    Args:
        history: Existing conversation history as a list of MessageParam dicts.
        new_user_message: The new user message text to append.

    Returns:
        Updated messages list with the new user message appended.
    """
    return history + [{"role": "user", "content": new_user_message}]
