from __future__ import annotations

from typing import AsyncIterator


class StreamHandler:
    """Handles streaming responses from Claude."""

    async def handle_stream(self, stream: AsyncIterator) -> AsyncIterator[str]:
        async for event in stream:
            if event.type == "content_block_delta" and event.delta.text:
                yield event.delta.text
