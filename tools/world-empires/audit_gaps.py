"""Audit internal gaps in the principal atlas, before editorial additions."""

import csv
from collections import defaultdict
from pathlib import Path
import sys

from shapely import STRtree, make_valid, union_all
from shapely.geometry import shape

from cliopatria import RECONSTRUCTIONS, label, records


def gaps(rows, shapes):
    # Catch reappearances under different names and IDs as well.
    by_bounds = defaultdict(list)
    for i, g in enumerate(shapes):
        candidates = by_bounds[g.bounds]
        match = next((j for j in candidates if g.equals(shapes[j])), None)
        if match is None:
            candidates.append(i)
            match = i
        rows[i]["Geometry"] = match + 1
    found = defaultdict(list)
    for field in ("Name", "Wikidata", "SeshatID", "Geometry"):
        groups = defaultdict(list)
        for i, row in enumerate(rows):
            if row[field]:
                groups[row[field]].append(i)
        for group in groups.values():
            group.sort(key=lambda i: rows[i]["FromYear"])
            prev = group[0]
            for i in group[1:]:
                end = rows[prev]["ToYear"]
                first = end + 1 or 1
                last = rows[i]["FromYear"] - 1 or -1
                if first <= last:
                    found[prev, i, first, last].append(field)
                if rows[i]["ToYear"] > end:
                    prev = i
    return found


def coverage(rows, shapes, index, shared, first, last):
    # Clip once per neighbor. Recheck only when an overlapping row changes.
    changes = defaultdict(list)
    changes[first] = []
    for i in index.query(shared):
        a = max(first, rows[i]["FromYear"])
        b = min(last, rows[i]["ToYear"])
        if a > b:
            continue
        clip = shared.intersection(shapes[i])
        if clip.area:
            changes[a].append((i, clip))
            if b < last:
                changes[b + 1 or 1].append((i, None))
    active = {}
    for year in sorted(changes):
        for i, clip in changes[year]:
            if clip is None:
                del active[i]
            else:
                active[i] = clip
        lead = max(active, key=lambda i: active[i].area, default=None)
        yield union_all(list(active.values())).area / shared.area, year, (
            rows[lead]["Name"] if lead is not None else ""
        )


def audit(cache):
    rows, shapes = [], []
    for f in records(cache):
        p = f["properties"]
        if p["Type"] != "POLITY" or p["Name"].startswith("("):
            continue
        rows.append(dict(p, Name=label(p["Name"]), ToYear=p["ToYear"] or -1))
        g = shape(f["geometry"])
        shapes.append(g if g.is_valid else make_valid(g))
    index = STRtree(shapes)
    yield (
        "first",
        "last",
        "before",
        "after",
        "keys",
        "outline",
        "min_pct",
        "max_pct",
        "min_year",
        "largest_at_min",
        "atlas_action",
    )
    for (i, j, a, b), fields in sorted(
        gaps(rows, shapes).items(), key=lambda item: -item[0][2]
    ):
        x, y = shapes[i], shapes[j]
        shared = x.intersection(y)
        info = [a, b, rows[i]["Name"], rows[j]["Name"], "+".join(fields)]
        if not shared.area:
            yield info + ["disjoint", "-", "-", "-", "-", "unchanged"]
            continue
        values = list(coverage(rows, shapes, index, shared, a, b))
        low, year, name = min(values)
        yield info + [
            "equal" if x.equals(y) else "changed",
            round(100 * low, 3),
            round(100 * max(values)[0], 3),
            year,
            name or "-",
            (
                "reconstructed"
                if (rows[i]["Name"], a, b) in RECONSTRUCTIONS
                else "unchanged"
            ),
        ]


if __name__ == "__main__":
    csv.writer(sys.stdout, delimiter="\t", lineterminator="\n").writerows(
        audit(Path(sys.argv[1]))
    )
