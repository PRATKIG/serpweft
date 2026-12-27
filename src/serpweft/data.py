"""Load Search Console data that has both a query and a page on every row."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

COLUMNS = {
    "query": {"query", "top queries", "keyword", "search query"},
    "page": {"page", "top pages", "url", "landing page"},
    "clicks": {"clicks", "url clicks"},
    "impressions": {"impressions"},
    "position": {"position", "average position", "avg. position", "avg position"},
}


@dataclass
class Row:
    query: str
    page: str
    clicks: int
    impressions: int
    position: float

    @property
    def ctr(self) -> float:
        return self.clicks / self.impressions if self.impressions else 0.0


def _number(text: str) -> float:
    return float(text.replace(",", "").strip() or 0)


def load(path: str | Path) -> list[Row]:
    """Read a CSV and merge repeated query and page pairs, such as one row per day."""
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        header = {name.strip().lower(): name for name in reader.fieldnames or []}
        found = {key: next((header[n] for n in header if n in names), None) for key, names in COLUMNS.items()}
        if missing := [key for key, name in found.items() if name is None]:
            raise ValueError(f"{path} has no column for: {', '.join(missing)}")
        totals: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0, 0, 0])
        for number, record in enumerate(reader, 2):
            try:
                clicks, impressions, position = (
                    _number(record[found[k]] or "") for k in ("clicks", "impressions", "position")
                )
            except ValueError as error:
                raise ValueError(f"{path}, line {number}: {error}") from error
            total = totals[record[found["query"]].strip().lower(), record[found["page"]].strip()]
            total[0] += clicks
            total[1] += impressions
            total[2] += position * impressions
    return [Row(q, p, int(c), int(i), weighted / i) for (q, p), (c, i, weighted) in totals.items() if i]
