"""Small in-memory clipboard history store."""

from collections import deque


class ClipboardHistory:
    """Keep unique recent text snippets, newest first."""

    def __init__(self, limit: int = 20) -> None:
        if limit < 1:
            raise ValueError("limit must be at least 1")
        self._items: deque[str] = deque(maxlen=limit)

    def add(self, text: str) -> None:
        value = text.strip()
        if not value:
            return
        try:
            self._items.remove(value)
        except ValueError:
            pass
        self._items.appendleft(value)

    def items(self) -> list[str]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()
