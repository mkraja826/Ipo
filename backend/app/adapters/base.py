from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Generic, Protocol, TypeVar
import asyncio
import time

T = TypeVar("T")

@dataclass(frozen=True)
class Observation(Generic[T]):
    data: T
    source: str
    observed_at: datetime
    fetched_at: datetime
    stale: bool = False
    mock: bool = False

class Adapter(Protocol[T]):
    async def fetch(self) -> Observation[T]: ...

class CachedAdapter(Generic[T]):
    def __init__(self, adapter: Adapter[T], ttl: int = 600, timeout: int = 15, attempts: int = 3):
        if not 300 <= ttl <= 900 or timeout <= 0 or attempts < 1:
            raise ValueError("Invalid cache or retry settings")
        self.adapter, self.ttl, self.timeout, self.attempts = adapter, ttl, timeout, attempts
        self.last: Observation[T] | None = None
        self.expires = 0.0
        self.lock = asyncio.Lock()

    async def fetch(self) -> Observation[T]:
        async with self.lock:
            if self.last is not None and time.monotonic() < self.expires:
                return self.last
            for attempt in range(self.attempts):
                try:
                    self.last = await asyncio.wait_for(self.adapter.fetch(), self.timeout)
                    self.expires = time.monotonic() + self.ttl
                    return self.last
                except (OSError, TimeoutError):
                    if attempt + 1 < self.attempts:
                        await asyncio.sleep(2 ** attempt)
            if self.last is not None:
                return replace(self.last, stale=True)
            raise OSError("Source unavailable; no cached observation")
