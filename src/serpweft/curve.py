"""Click-through rate by position, learned from the site's own data."""

from __future__ import annotations

from collections import defaultdict

from .data import Row

LAST = 20


class Curve:
    """A rate per position that never rises as position gets worse.

    Raw buckets are noisy, so neighbours that break the order are merged (isotonic regression by
    pooling adjacent violators), weighted by impressions.
    """

    def __init__(self, rows: list[Row]):
        clicks: dict[int, int] = defaultdict(int)
        seen: dict[int, int] = defaultdict(int)
        for row in rows:
            clicks[self.bucket(row.position)] += row.clicks
            seen[self.bucket(row.position)] += row.impressions
        blocks: list[list[float]] = []  # clicks, impressions, last position covered
        for place in sorted(seen):
            blocks.append([clicks[place], seen[place], place])
            while len(blocks) > 1 and blocks[-1][0] / blocks[-1][1] > blocks[-2][0] / blocks[-2][1]:
                c, i, end = blocks.pop()
                blocks[-1] = [blocks[-1][0] + c, blocks[-1][1] + i, end]
        self.steps = [(int(end), c / i) for c, i, end in blocks]

    @staticmethod
    def bucket(position: float) -> int:
        return min(max(round(position), 1), LAST)

    def rate(self, position: float) -> float:
        place = self.bucket(position)
        return next((rate for end, rate in self.steps if place <= end), self.steps[-1][1] if self.steps else 0.0)
