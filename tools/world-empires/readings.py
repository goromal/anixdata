"""Extract a secondary reading index from a World Empires JSON export."""

from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote
import json
import sys
import re

from cliopatria import label, records


# World Empires uses astronomical years. Cliopatria uses signed BCE years.
def year(n):
    return n if n > 0 else n - 1


def key(title):
    return unquote(title.split("/wiki/")[-1]).replace("_", " ").casefold().strip()


def extract(record, field, start, end):
    return [
        [year(row[start]), year(row[end]), row["name"]]
        for row in record[field]
        if row.get("name")
        and isinstance(row.get(start), int)
        and isinstance(row.get(end), int)
        and row[start] <= row[end]
    ]


def build(cache, source):
    data = json.loads(source.read_text())
    by_title = defaultdict(list)
    for e in data["entries"]:
        if e["sources"] and e["wikipedia_url"].startswith(
            "https://en.wikipedia.org/wiki/"
        ):
            by_title[key(e["wikipedia_url"])].append(e)
    index = {}
    readings = {}
    for feature in records(cache):
        p = feature["properties"]
        if p["Name"].startswith("("):
            continue
        # No fuzzy matches. Require an identical article and overlapping dates.
        candidates = [
            e
            for e in by_title[key(p["Wikipedia"])]
            if year(e["start_year"]) <= p["ToYear"]
            and year(e["end_year"]) >= p["FromYear"]
        ]
        name = label(p["Name"])
        if len(candidates) > 1:
            candidates = [e for e in candidates if key(e["name"]) == key(name)]
        if len(candidates) != 1:
            continue
        e = candidates[0]
        slug = e["slug"]
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            continue
        links = index.setdefault(name, {})
        links.setdefault(p["Wikipedia"], set()).add(slug)
        if slug in readings:
            continue
        readings[slug] = dict(
            name=e["name"],
            start=year(e["start_year"]),
            end=year(e["end_year"]),
            capitals=extract(e, "capitals", "from_year", "to_year"),
            rulers=extract(e, "rulers", "reign_start", "reign_end"),
            aliases=e["alt_names"][:5],
        )
    output = (
        Path(__file__).resolve().parents[2] / "data/z-pages/world-empires/readings.js"
    )
    obj = dict(
        edition=data["last_changed"],
        entries=readings,
        index={n: {k: sorted(v) for k, v in ids.items()} for n, ids in index.items()},
    )
    output.write_text(
        "const readings = "
        + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )
    print(len(index), "map names matched to", len(readings), "reading entries")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
