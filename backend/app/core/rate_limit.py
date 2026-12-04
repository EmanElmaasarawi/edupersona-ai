import time
from collections import defaultdict, deque
from threading import Lock


class RateLimiter:
    """نافذة منزلقة في الذاكرة (تكفي لسيرفر واحد)."""

    def __init__(self, limit: int, window_seconds: int, clock=time.monotonic):
        self.limit = limit
        self.window = window_seconds
        self._clock = clock
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = self._clock()
        with self._lock:
            if len(self._hits) > 10_000:
                for old in [k for k, v in self._hits.items() if not v or now - v[-1] >= self.window]:
                    del self._hits[old]
            hits = self._hits[key]
            while hits and now - hits[0] >= self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True
