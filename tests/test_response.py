"""Tests for response processing utilities."""

from dataclasses import dataclass
from src.thinking.response import (
    separate_content_blocks,
    extract_thinking_text,
    extract_response_text,
)


@dataclass
class MockBlock:
    type: str
    thinking: str = ""
    text: str = ""
    data: str = ""


def test_separate_content_blocks():
    content = [
        MockBlock(type="thinking", thinking="Let me think..."),
        MockBlock(type="thinking", thinking="Step 2..."),
        MockBlock(type="text", text="The answer is 42."),
    ]
    result = separate_content_blocks(content)
    assert len(result.thinking_blocks) == 2
    assert len(result.text_blocks) == 1
    assert len(result.redacted_blocks) == 0
    assert len(result.other_blocks) == 0


def test_separate_with_redacted():
    content = [
        MockBlock(type="thinking", thinking="reasoning"),
        MockBlock(type="redacted_thinking", data="encrypted"),
        MockBlock(type="text", text="answer"),
    ]
    result = separate_content_blocks(content)
    assert len(result.thinking_blocks) == 1
    assert len(result.redacted_blocks) == 1
    assert len(result.text_blocks) == 1


def test_separate_empty():
    result = separate_content_blocks([])
    assert len(result.thinking_blocks) == 0
    assert len(result.text_blocks) == 0


def test_extract_thinking_text():
    content = [
        MockBlock(type="thinking", thinking="Step 1"),
        MockBlock(type="thinking", thinking="Step 2"),
        MockBlock(type="text", text="Final"),
    ]
    assert extract_thinking_text(content) == "Step 1\nStep 2"


def test_extract_response_text():
    content = [
        MockBlock(type="thinking", thinking="reasoning"),
        MockBlock(type="text", text="Part 1"),
        MockBlock(type="text", text="Part 2"),
    ]
    assert extract_response_text(content) == "Part 1\nPart 2"


def test_extract_thinking_text_empty():
    content = [MockBlock(type="text", text="just text")]
    assert extract_thinking_text(content) == ""
