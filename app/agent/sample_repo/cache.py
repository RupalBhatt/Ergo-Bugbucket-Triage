"""A small in-memory TTL cache shared by worker threads."""

import time


class TTLCache:
    def __init__(self, ttl_seconds: float = 60.0):
        self.ttl = ttl_seconds
        self._data = {}  # key -> (value, expires_at)

    def set(self, key, value):
        self._data[key] = (value, time.time() + self.ttl)

    def get(self, key):
        entry = self._data.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if expires_at < time.time():
            del self._data[key]
            return None
        return value

    def cleanup(self):
        """Remove all expired entries. Called periodically by a background thread."""
        now = time.time()
        for key, (_, expires_at) in list(self._data.items()):
            if expires_at < now:
                del self._data[key]
