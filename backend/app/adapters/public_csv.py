"""Explicitly configured, permitted public CSV downloads; no credentials."""
import csv
import io
from datetime import datetime, timezone
from urllib.parse import urlparse
import httpx
from .base import Observation

class PublicCSVAdapter:
    def __init__(self, url: str, allowed_hosts: set[str], columns: set[str], max_bytes: int = 10_000_000):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in allowed_hosts or parsed.username or parsed.password:
            raise ValueError("Unapproved source URL")
        self.url, self.columns, self.max_bytes = url, columns, max_bytes

    async def fetch(self) -> Observation[list[dict]]:
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=False) as client:
                async with client.stream("GET", self.url) as response:
                    response.raise_for_status()
                    data = bytearray()
                    async for chunk in response.aiter_bytes():
                        data.extend(chunk)
                        if len(data) > self.max_bytes:
                            raise OSError("Source exceeds size limit")
            reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            if not self.columns <= set(reader.fieldnames or []):
                raise OSError("Source schema changed")
            rows = [{k: (row[k] or "").strip() or None for k in self.columns} for row in reader]
        except (httpx.HTTPError, UnicodeError, csv.Error) as exc:
            raise OSError("Public CSV unavailable") from exc
        now = datetime.now(timezone.utc)
        return Observation(rows, self.url, now, now)
