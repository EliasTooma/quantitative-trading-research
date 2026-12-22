"""Build a self-contained comparison viewer from published tables."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = ("Strategy", "Position Limit", "Policy", "Benchmark")


def rows(name):
    with (ROOT / "research" / f"{name}.csv").open(encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def key(row):
    return tuple(row[k] for k in KEY)


def index(name):
    records = list(rows(name))
    lookup = {key(r): r for r in records}
    if len(records) != len(lookup):
        raise ValueError(f"Duplicate comparison in {name}")
    return lookup


def build():
    results = index("19-results")
    stats = index("20-statistical_summary")
    annual = list(rows("19-annual"))
    if results.keys() != stats.keys() or len(results) != 10 or len(annual) != 110:
        raise ValueError("Incomplete comparison grid")
    data = []
    for k, row in results.items():
        years = sorted((r for r in annual if key(r) == k), key=lambda r: r["Year"])
        if [int(r["Year"]) for r in years] != list(range(2015, 2026)):
            raise ValueError(f"Invalid calendar for {k}")
        data.append(dict(row, **stats[k], years=years))
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace("/*DATA*/", payload)


if __name__ == "__main__":
    (ROOT / "explorer.html").write_text(build(), encoding="utf8", newline="\n")
