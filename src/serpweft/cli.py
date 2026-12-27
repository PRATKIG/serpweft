from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict

from . import Curve, __version__, competing, load, low_clicks, nearly_there, without_brand


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="serpweft", description="Find missed clicks in Search Console data.")
    parser.add_argument("csv", help="rows with query, page, clicks, impressions and position")
    parser.add_argument("--brand", help="regular expression for brand queries to leave out")
    parser.add_argument("--top", type=int, default=5, help="rows per section (default 5)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    try:
        rows = load(args.csv)
        if args.brand:
            rows = without_brand(rows, args.brand)
        if not rows:
            raise ValueError("no rows with impressions")
    except (OSError, ValueError, re.error) as error:
        print(f"serpweft: {error}", file=sys.stderr)
        return 1

    curve = Curve(rows)
    low, near, rivals = low_clicks(rows, curve), nearly_there(rows, curve), competing(rows)
    if args.json:
        print(json.dumps({
            "curve": {end: round(rate, 4) for end, rate in curve.steps},
            "low_clicks": [{**asdict(f), "missed": f.missed} for f in low],
            "nearly_there": [asdict(f) for f in near],
            "competing": [asdict(f) for f in rivals],
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"{len(rows)} query and page pairs, {sum(r.clicks for r in rows):,} clicks, "
          f"{sum(r.impressions for r in rows):,} impressions")
    print("Your click rate by position: " + ", ".join(f"{p}: {curve.rate(p):.1%}" for p in (1, 3, 5, 10)))
    print("\nClicked less than their position predicts (rewrite the title and description)")
    for f in low[:args.top]:
        print(f"  {f.page}\n    {f.clicks:,} clicks, {f.expected:,.0f} expected. Biggest loss: \"{f.worst_query}\"")
    print("\nAlmost on page one (improve the page, add internal links)")
    for f in near[:args.top]:
        print(f"  \"{f.query}\" at {f.position:.1f}, about +{f.gain:,.0f} clicks at position 5\n    {f.page}")
    print("\nPages competing for one query (merge them or separate their topics)")
    for f in rivals[:args.top]:
        print(f"  \"{f.query}\"")
        for page, share, position in f.pages:
            print(f"    {share:>4.0%} of impressions at {position:.1f}  {page}")
    for name, items in (("low-click pages", low), ("near-page-one queries", near), ("competing pages", rivals)):
        if not items:
            print(f"\nNo {name} found.")
    return 0
