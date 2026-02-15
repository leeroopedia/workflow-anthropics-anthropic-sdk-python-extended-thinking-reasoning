# Extended Thinking Reasoning with Claude

> Enable Claude's step-by-step reasoning before responding, giving you visibility into the model's thought process and improving output quality on complex tasks.

## Overview

### What is this?

Extended thinking is a feature of the Anthropic Messages API that lets Claude "think out loud" before giving its final answer. When enabled, Claude allocates a dedicated token budget for internal reasoning, producing both a thinking trace and a response. This repository provides ready-to-run scripts and reusable utilities for working with extended thinking in Python.

### Why use this?

Complex problems -- math, logic, code analysis, multi-step reasoning -- benefit from structured deliberation. Without extended thinking, Claude generates answers in a single pass. With it, the model reasons through the problem step by step, often producing more accurate and well-structured responses. This workflow also lets you inspect that reasoning, which is useful for debugging, auditing, or building educational tools.

### When to use this?

Use extended thinking when:

- The task involves multi-step reasoning (math, logic puzzles, code review)
- You need transparency into the model's decision-making process
- Response quality matters more than latency
- You're building applications that display chain-of-thought to users

**Example use cases:**
- Solving math problems with visible work
- Code analysis with step-by-step explanation
- Complex question answering with reasoning traces
- Educational tools that show how an answer was derived

---

## Quick Start

### Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com/)
- A model that supports extended thinking (e.g., `claude-sonnet-4-5-20250929`)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-anthropics-anthropic-sdk-python-extended-thinking-reasoning.git
cd workflow-anthropics-anthropic-sdk-python-extended-thinking-reasoning
pip install -r requirements.txt
```

### Set your API key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# Simple request with thinking enabled
python scripts/basic_thinking.py

# Custom prompt
python scripts/basic_thinking.py --prompt "Prove that the square root of 2 is irrational"

# Streaming output (see thinking in real-time)
python scripts/streaming_thinking.py

# Multi-turn conversation with thinking context preserved
python scripts/multi_turn_thinking.py
```

---

## Project Structure

```
workflow-anthropics-anthropic-sdk-python-extended-thinking-reasoning/
├── README.md
├── requirements.txt
├── scripts/
│   ├── basic_thinking.py          # Single-turn thinking request
│   ├── streaming_thinking.py      # Real-time streamed thinking
│   └── multi_turn_thinking.py     # Multi-turn with thinking context
├── src/
│   ├── __init__.py
│   ├── client.py                  # Anthropic client factory
│   ├── thinking/
│   │   ├── __init__.py
│   │   ├── config.py              # Thinking configuration builder
│   │   ├── response.py            # Response block separation
│   │   └── conversation.py        # Multi-turn message management
│   └── streaming/
│       ├── __init__.py
│       └── handler.py             # Streaming event handler
├── tests/
│   ├── __init__.py
│   ├── test_thinking_config.py
│   ├── test_response.py
│   └── test_conversation.py
└── .gitignore
```

**Why this structure?** The code is organized by responsibility: `src/thinking/` handles configuration and response processing, `src/streaming/` handles real-time event processing, and `scripts/` provides entry points for each use case. This separates reusable library code from executable scripts.

---

## Configuration

### Thinking Modes

| Mode | Description | When to use |
|------|-------------|-------------|
| `enabled` | Fixed token budget for thinking | When you want predictable thinking cost |
| `adaptive` | Model decides whether and how much to think | General-purpose, good default |
| `disabled` | No thinking (standard behavior) | When speed matters over quality |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | Claude model identifier | `claude-sonnet-4-5-20250929` |
| `--max-tokens` | Maximum total output tokens | `16000` |
| `--budget` | Thinking token budget (for `enabled` mode) | `10000` |
| `--mode` | Thinking mode (`enabled`, `disabled`, `adaptive`) | `enabled` |
| `--prompt` | User prompt to send | A math problem |

### Budget Sizing

- `budget_tokens` must be >= 1024
- `budget_tokens` must be less than `max_tokens`
- Larger budgets allow more thorough reasoning but increase latency and cost
- Start with 5,000-10,000 for typical tasks; use 50,000+ for complex analysis

---

## Detailed Usage

### Step 1: Basic Thinking Request

The simplest way to use extended thinking -- send a request and get back both the thinking trace and the response:

```bash
python scripts/basic_thinking.py --prompt "What is 127 * 389?" --budget 5000
```

The output separates thinking blocks (the model's internal reasoning) from text blocks (the final answer).

### Step 2: Streaming Thinking

For real-time display of the thinking process as it happens:

```bash
python scripts/streaming_thinking.py --prompt "Explain why P != NP is hard to prove"
```

Thinking content streams first, followed by the response text. This is useful for UIs that want to show a "thinking" indicator or display reasoning live.

### Step 3: Multi-Turn Conversations

Extended thinking context carries across conversation turns. The script preserves `ThinkingBlock` and `RedactedThinkingBlock` objects in the message history so Claude can reference prior reasoning:

```bash
# Run with pre-defined demo prompts
python scripts/multi_turn_thinking.py

# Interactive mode
python scripts/multi_turn_thinking.py --interactive
```

### Using as a Library

You can import the utilities directly:

```python
from src.client import create_client
from src.thinking.config import build_thinking_config
from src.thinking.response import separate_content_blocks, extract_thinking_text
from src.thinking.conversation import message_to_assistant_param

client = create_client()
config = build_thinking_config("enabled", budget_tokens=8000)

response = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=16000,
    thinking=config,
    messages=[{"role": "user", "content": "Your question here"}],
)

thinking = extract_thinking_text(response.content)
separated = separate_content_blocks(response.content)
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses type hints throughout. Run type checking with:

```bash
pip install mypy
mypy src/
```

---

## References

- [Anthropic Extended Thinking Documentation](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking)
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [Anthropic API Reference](https://docs.anthropic.com/en/api/messages)

---

## License

MIT
