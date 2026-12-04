"""تخزين مؤقت في الذاكرة. قاعدة البيانات النهائية TBD: استبدلي هذا الملف فقط."""
from collections import OrderedDict
from threading import Lock

from domain.entities import Session


class InMemorySessionRepository:
    def __init__(self, max_sessions: int = 5000):
        self._items: OrderedDict[str, Session] = OrderedDict()
        self._max = max_sessions
        self._lock = Lock()

    def save(self, session: Session) -> None:
        with self._lock:
            self._items[session.id] = session
            self._items.move_to_end(session.id)
            while len(self._items) > self._max:
                self._items.popitem(last=False)

    def get(self, session_id: str) -> Session | None:
        return self._items.get(session_id)
