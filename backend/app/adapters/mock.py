from datetime import datetime, timezone
from .base import Observation

class MockIPOAdapter:
    async def fetch(self) -> Observation[list[dict]]:
        now = datetime.now(timezone.utc)
        return Observation([
            {"id": "mock-1", "name": "Fictional Mainboard IPO", "board": "mainboard", "status": "open", "price_low": 95, "price_high": 100, "lot_size": 150, "qib_x": 2.0, "nii_x": None, "retail_x": 3.0, "total_x": None},
            {"id": "mock-2", "name": "Fictional SME IPO", "board": "sme", "status": "upcoming", "price_low": None, "price_high": None, "lot_size": None, "qib_x": None, "nii_x": None, "retail_x": None, "total_x": None}
        ], "mock", now, now, mock=True)
