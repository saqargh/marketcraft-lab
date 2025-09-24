import threading
from collections import defaultdict
from collections.abc import Callable
from typing import Any


class InProcBus:
    """A simple in-process pub/sub bus usable as a Kafka stand-in for dev."""

    def __init__(self) -> None:
        self._subs: dict[str, list[Callable[[Any], None]]] = defaultdict(list)
        self._lock = threading.Lock()

    def subscribe(self, topic: str, callback: Callable[[Any], None]) -> None:
        with self._lock:
            self._subs[topic].append(callback)

    def publish(self, topic: str, message: Any) -> None:
        with self._lock:
            callbacks = list(self._subs.get(topic, []))
        for cb in callbacks:
            try:
                cb(message)
            except Exception:
                # dev bus: drop on error
                pass


BUS = InProcBus()
