"""Tests for multi-turn conversation utilities."""

from dataclasses import dataclass, field
from typing import List
from src.thinking.conversation import message_to_assistant_param, build_conversation_messages


@dataclass
class MockBlock:
    type: str
    thinking: str = ""
    text: str = ""
    signature: str = ""
    data: str = ""


@dataclass
class MockMessage:
    content: List[MockBlock] = field(default_factory=list)


def test_message_to_assistant_param_thinking():
    msg = MockMessage(content=[
        MockBlock(type="thinking", thinking="Let me reason...", signature="sig123"),
        MockBlock(type="text", text="The answer is 42."),
    ])
    param = message_to_assistant_param(msg)
    assert param["role"] == "assistant"
    assert len(param["content"]) == 2
    assert param["content"][0] == {
        "type": "thinking",
        "thinking": "Let me reason...",
        "signature": "sig123",
    }
    assert param["content"][1] == {
        "type": "text",
        "text": "The answer is 42.",
    }


def test_message_to_assistant_param_redacted():
    msg = MockMessage(content=[
        MockBlock(type="redacted_thinking", data="encrypted_data"),
        MockBlock(type="text", text="response"),
    ])
    param = message_to_assistant_param(msg)
    assert param["content"][0] == {
        "type": "redacted_thinking",
        "data": "encrypted_data",
    }


def test_build_conversation_messages():
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": [{"type": "text", "text": "Hi!"}]},
    ]
    result = build_conversation_messages(history, "How are you?")
    assert len(result) == 3
    assert result[-1] == {"role": "user", "content": "How are you?"}
    # Original history should not be modified
    assert len(history) == 2


def test_build_conversation_messages_empty_history():
    result = build_conversation_messages([], "First message")
    assert len(result) == 1
    assert result[0] == {"role": "user", "content": "First message"}
