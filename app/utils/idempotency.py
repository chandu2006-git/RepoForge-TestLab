"""Request deduplication keyed by the Idempotency-Key header."""

import hashlib
import time


class IdempotencyConflictError(Exception):
    """Raised when a key is reused with a different payload."""


def fingerprint(payload: str) -> str:
    return hashlib.sha256(payload.encode()).hexdigest()


class IdempotencyStore:
    """Small TTL cache mapping request keys to order ids."""

    def __init__(self, ttl_seconds: int = 3600) -> None:
        self._ttl = ttl_seconds
        self._entries: dict[str, tuple[float, str, str]] = {}

    def lookup(self, key: str, payload: str) -> str | None:
        entry = self._entries.get(key)
        if entry is None:
            return None
        stored_at, digest, order_id = entry
        if time.monotonic() - stored_at > self._ttl:
            del self._entries[key]
            return None
        if digest != fingerprint(payload):
            raise IdempotencyConflictError("Idempotency-Key reused with a different payload")
        return order_id

    def remember(self, key: str, payload: str, order_id: str) -> None:
        self._entries[key] = (time.monotonic(), fingerprint(payload), order_id)

    def clear(self) -> None:
        self._entries.clear()
