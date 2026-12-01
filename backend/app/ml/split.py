from datetime import date

def chronological_split(rows: list[dict], test_start: date):
    """Explicit date boundary; keep all IPOs on the same listing day together."""
    train, test = [], []
    seen = set()
    for row in rows:
        identifier = row["ipo_id"]
        if identifier in seen:
            raise ValueError("Duplicate IPO")
        seen.add(identifier)
        day = date.fromisoformat(row["listing_date"])
        (train if day < test_start else test).append(row)
    if not train or not test:
        raise ValueError("Both partitions require observations")
    return train, test
