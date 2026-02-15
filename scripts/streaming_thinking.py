#!/usr/bin/env python3
"""Streaming extended thinking example.

Streams a response with extended thinking enabled, displaying the
thinking process in real-time followed by the response text.

Usage:
    python scripts/streaming_thinking.py
    python scripts/streaming_thinking.py --budget 5000
    python scripts/streaming_thinking.py --prompt "Explain quantum entanglement"
"""

import argparse
import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.client import create_client
from src.thinking.config import build_thinking_config
from src.streaming.handler import StreamingThinkingHandler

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
        "--prompt",
        default=DEFAULT_PROMPT,
        help="User prompt to send",
    )
    args = parser.parse_args()

    client = create_client()
    thinking_config = build_thinking_config(mode="enabled", budget_tokens=args.budget)

    logger.info("Starting streaming request with thinking budget=%d", args.budget)

    handler = StreamingThinkingHandler(
        thinking_output=sys.stdout,
        text_output=sys.stdout,
        on_thinking_start=lambda: print("\n=== Thinking ===\n"),
        on_text_start=lambda: print("\n\n=== Response ===\n"),
    )

    with client.messages.stream(
        model=args.model,
        max_tokens=args.max_tokens,
        thinking=thinking_config,
        messages=[{"role": "user", "content": args.prompt}],
    ) as stream:
        for event in stream:
            handler.handle_event(event)

    print()  # Final newline
    logger.info("Streaming complete.")


if __name__ == "__main__":
    main()
