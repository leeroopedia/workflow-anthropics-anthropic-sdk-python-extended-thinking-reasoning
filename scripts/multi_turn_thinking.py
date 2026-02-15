#!/usr/bin/env python3
"""Multi-turn conversation with extended thinking.

Demonstrates how to maintain thinking context across multiple
conversation turns with Claude's extended thinking feature.

Usage:
    python scripts/multi_turn_thinking.py
    python scripts/multi_turn_thinking.py --budget 5000
    python scripts/multi_turn_thinking.py --turns 3
"""

import argparse
import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.client import create_client
from src.thinking.config import build_thinking_config
from src.thinking.response import separate_content_blocks
from src.thinking.conversation import message_to_assistant_param, build_conversation_messages

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-4-5-20250929"
DEFAULT_MAX_TOKENS = 16_000
DEFAULT_BUDGET = 10_000

# Pre-defined conversation turns for demonstration
DEMO_TURNS = [
    "What are the three main principles of object-oriented programming?",
    "Can you give a concrete Python example that uses all three principles?",
    "What are common mistakes beginners make when applying these principles?",
]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=DEFAULT_MAX_TOKENS,
        help=f"Maximum output tokens (default: {DEFAULT_MAX_TOKENS})",
    )
    parser.add_argument(
        "--budget",
        type=int,
        default=DEFAULT_BUDGET,
        help=f"Thinking token budget (default: {DEFAULT_BUDGET})",
    )
    parser.add_argument(
        "--turns",
        type=int,
        default=len(DEMO_TURNS),
        help=f"Number of conversation turns (default: {len(DEMO_TURNS)})",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Use interactive input instead of demo prompts",
    )
    args = parser.parse_args()

    client = create_client()
    thinking_config = build_thinking_config(mode="enabled", budget_tokens=args.budget)

    messages: list = []

    for turn_idx in range(args.turns):
        # Get user input
        if args.interactive:
            user_input = input(f"\n[Turn {turn_idx + 1}] You: ").strip()
            if not user_input:
                print("Empty input, ending conversation.")
                break
        else:
            if turn_idx >= len(DEMO_TURNS):
                break
            user_input = DEMO_TURNS[turn_idx]

        print(f"\n{'='*60}")
        print(f"Turn {turn_idx + 1}: {user_input}")
        print(f"{'='*60}")

        messages = build_conversation_messages(messages, user_input)

        logger.info("Sending turn %d with %d messages", turn_idx + 1, len(messages))

        response = client.messages.create(
            model=args.model,
            max_tokens=args.max_tokens,
            thinking=thinking_config,
            messages=messages,
        )

        separated = separate_content_blocks(response.content)

        # Show thinking summary (truncated for multi-turn readability)
        if separated.thinking_blocks:
            thinking_text = separated.thinking_blocks[0].thinking
            preview = thinking_text[:200] + "..." if len(thinking_text) > 200 else thinking_text
            print(f"\n[Thinking preview: {preview}]")

        if separated.redacted_blocks:
            print(f"\n[{len(separated.redacted_blocks)} redacted thinking block(s)]")

        # Show response
        if separated.text_blocks:
            print(f"\nClaude:")
            for block in separated.text_blocks:
                print(block.text)

        # Convert response to assistant message param (preserves thinking blocks)
        assistant_param = message_to_assistant_param(response)
        messages.append(assistant_param)

        print(f"\n--- Usage: {response.usage.input_tokens} input, "
              f"{response.usage.output_tokens} output tokens ---")

    print("\nConversation complete.")


if __name__ == "__main__":
    main()
