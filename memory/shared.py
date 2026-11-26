"""
Shared Memory for the Multi-Agent Framework.

All agents read from and write to this shared memory.
"""

from typing import Any


class SharedMemory:

    def __init__(self):

        self._memory = {}

    def write(self, key: str, value: Any):

        self._memory[key] = value

    def read(self, key: str):

        return self._memory.get(key)

    def exists(self, key: str):

        return key in self._memory

    def remove(self, key: str):

        if key in self._memory:
            del self._memory[key]

    def clear(self):

        self._memory.clear()

    def get_all(self):

        return self._memory