"""Streaming handler for extended thinking responses.

Processes streamed events and dispatches thinking vs. text content
to user-provided callbacks.
"""

from __future__ import annotations

import logging
import sys
from typing import Any, Callable, Optional, TextIO

logger = logging.getLogger(__name__)


class StreamingThinkingHandler:
    """Processes streaming events from an extended thinking response.

    Tracks the transition between thinking and text phases and dispatches
    content to configurable output targets.

    Args:
        thinking_output: Writable file-like object for thinking content.
            Defaults to sys.stderr.
        text_output: Writable file-like object for text content.
            Defaults to sys.stdout.
        on_thinking_start: Optional callback invoked when thinking begins.
        on_text_start: Optional callback invoked when text output begins.

    Examples:
        >>> handler = StreamingThinkingHandler()
        >>> with client.messages.stream(...) as stream:
        ...     for event in stream:
        ...         handler.handle_event(event)
    """

    def __init__(
        self,
        thinking_output: Optional[TextIO] = None,
        text_output: Optional[TextIO] = None,
        on_thinking_start: Optional[Callable[[], None]] = None,
        on_text_start: Optional[Callable[[], None]] = None,
    ) -> None:
        self._thinking_output = thinking_output or sys.stderr
        self._text_output = text_output or sys.stdout
        self._on_thinking_start = on_thinking_start
        self._on_text_start = on_text_start
        self._phase: str = "not-started"
        self._thinking_text: str = ""
        self._response_text: str = ""

    @property
    def phase(self) -> str:
        """Current processing phase: 'not-started', 'thinking', or 'text'."""
        return self._phase

    @property
    def thinking_text(self) -> str:
        """Accumulated thinking text received so far."""
        return self._thinking_text

    @property
    def response_text(self) -> str:
        """Accumulated response text received so far."""
        return self._response_text

    def handle_event(self, event: Any) -> None:
        """Process a single streaming event.

        Routes the event to the appropriate handler based on event type.

        Args:
            event: A parsed streaming event from MessageStream iteration.
        """
        event_type = getattr(event, "type", None)

        if event_type == "thinking":
            self._handle_thinking(event)
        elif event_type == "text":
            self._handle_text(event)

    def _handle_thinking(self, event: Any) -> None:
        """Handle a thinking event."""
        if self._phase == "not-started":
            self._phase = "thinking"
            if self._on_thinking_start:
                self._on_thinking_start()

        delta = getattr(event, "thinking", "")
        self._thinking_text += delta
        self._thinking_output.write(delta)
        self._thinking_output.flush()

    def _handle_text(self, event: Any) -> None:
        """Handle a text event."""
        if self._phase != "text":
            self._phase = "text"
            if self._on_text_start:
                self._on_text_start()

        delta = getattr(event, "text", "")
        self._response_text += delta
        self._text_output.write(delta)
        self._text_output.flush()
