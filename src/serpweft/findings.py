"""Three questions worth asking of Search Console data."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from math import sqrt

from .curve import Curve
from .data import Row


@dataclass
class LowClicks:
    page: str
    impressions: int
    clicks: int
    expected: float
    z: float
    worst_query: str

    @property
    def missed(self) -> float:
        return self.expected - self.clicks


@dataclass
class NearlyThere:
    query: str
    page: str
    position: float
    impressions: int
    gain: float


@dataclass
class Competing:
    query: str
    impressions: int
    pages: list[tuple[str, float, float]]  # page, share of impressions, position


def low_clicks(rows: list[Row], curve: Curve, *, min_missed: float = 10, min_z: float = 2) -> list[LowClicks]:
    """Pages clicked less than their positions predict, by more than chance explains."""
    pages: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        pages[row.page].append(row)
    found = []
    for page, group in pages.items():
        rates = [(row, curve.rate(row.position)) for row in group]
        expected = sum(row.impressions * rate for row, rate in rates)
        spread = sqrt(sum(row.impressions * rate * (1 - rate) for row, rate in rates))
        clicks = sum(row.clicks for row in group)
        z = (clicks - expected) / spread if spread else 0.0
        if z <= -min_z and expected - clicks >= min_missed:
            worst = max(rates, key=lambda pair: pair[0].impressions * pair[1] - pair[0].clicks)[0]
            found.append(LowClicks(page, sum(r.impressions for r in group), clicks, expected, z, worst.query))
    return sorted(found, key=lambda f: -f.missed)


def nearly_there(rows: list[Row], curve: Curve, *, target: int = 5, min_impressions: int = 100) -> list[NearlyThere]:
    """Queries ranking 8 to 20, ordered by the clicks position 5 would add."""
    found = [
        NearlyThere(r.query, r.page, r.position, r.impressions, r.impressions * curve.rate(target) - r.clicks)
        for r in rows
        if 7.5 <= r.position <= 20 and r.impressions >= min_impressions
    ]
    return sorted((f for f in found if f.gain >= 1), key=lambda f: -f.gain)


def competing(rows: list[Row], *, min_share: float = 0.2, min_impressions: int = 100) -> list[Competing]:
    """Queries where two or more pages each take a real share of the impressions."""
    queries: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        queries[row.query].append(row)
    found = []
    for query, group in queries.items():
        total = sum(r.impressions for r in group)
        rivals = [(r.page, r.impressions / total, r.position) for r in group if r.impressions / total >= min_share]
        if total >= min_impressions and len(rivals) > 1:
            found.append(Competing(query, total, sorted(rivals, key=lambda r: -r[1])))
    return sorted(found, key=lambda f: -f.impressions)


def without_brand(rows: list[Row], pattern: str) -> list[Row]:
    """Brand searches get far more clicks than others and would distort the curve."""
    brand = re.compile(pattern, re.I)
    return [r for r in rows if not brand.search(r.query)]
