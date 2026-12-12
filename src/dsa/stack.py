## Stack - (used for undo of the last return)
"""Time : O(1)"""
from typing import Any


class Stack:
    def __init__(self) -> None:
        self._items: list[Any] = []

    def push(self, value: Any) -> None:
        self._items.append(value)

    def pop(self) -> Any:
        """Remove and return the top value."""
        if not self._items:
            raise IndexError("empty stack - pop")

        top_item = self._items[-1]
        del self._items[-1]

        return top_item 

    def peek(self) -> Any:
        """Return the top value without removing it."""
        if not self._items:
            raise IndexError("empty stack - peek")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Returns True if list is empty, False if not"""
        return len(self._items) == 0

    def __len__(self) -> int:
        """Returns length of the list"""
        return len(self._items)