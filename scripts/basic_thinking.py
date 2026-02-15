#!/usr/bin/env python3
"""Basic extended thinking example.

Sends a single request with extended thinking enabled and displays
both the thinking process and the final response.

Usage:
    python scripts/basic_thinking.py
    python scripts/basic_thinking.py --budget 5000
    python scripts/basic_thinking.py --prompt "What is 27 * 453?"
    python scripts/basic_thinking.py --mode adaptive
"""

import argparse
import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.client import create_client
from src.thinking.config import build_thinking_config
from src.thinking.response import separate_content_blocks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-4-5-20250929"
DEFAULT_MAX_TOKENS = 16_000
DEFAULT_BUDGET = 10_000
DEFAULT_PROMPT = "What is the result of 27 * 453? Show your reasoning step by step."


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
        "--mode",
        choices=["enabled", "disabled", "adaptive"],
        default="enabled",
        help="Thinking mode (default: enabled)",
    )
    parser.add_argument(
        "--prompt",
        default=DEFAULT_PROMPT,
        help="User prompt to send",
    )
    args = parser.parse_args()

    client = create_client()
    thinking_config = build_thinking_config(mode=args.mode, budget_tokens=args.budget)

    logger.info("Sending request with thinking mode=%s", args.mode)

    response = client.messages.create(
        model=args.model,
        max_tokens=args.max_tokens,
        thinking=thinking_config,
        messages=[{"role": "user", "content": args.prompt}],
    )

    separated = separate_content_blocks(response.content)

    # Display thinking blocks
    if separated.thinking_blocks:
        print("\n=== Thinking ===\n")
        for block in separated.thinking_blocks:
            print(block.thinking)

    # Display redacted thinking blocks
    if separated.redacted_blocks:
        print(f"\n[{len(separated.redacted_blocks)} redacted thinking block(s)]")

    # Display response text
    if separated.text_blocks:
        print("\n=== Response ===\n")
        for block in separated.text_blocks:
            print(block.text)

    # Display usage
    print(f"\n--- Usage: {response.usage.input_tokens} input, "
          f"{response.usage.output_tokens} output tokens ---")


if __name__ == "__main__":
    main()
