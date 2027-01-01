"""Build the date index and independently loadable groups of Cliopatria shapes."""

from collections import defaultdict
from hashlib import sha256
import json
from urllib.request import urlretrieve
from zipfile import ZipFile

from shapely import make_valid, maximum_inscribed_circle
from shapely.geometry import shape

CLIO = "https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/v0.2.2/cliopatria.geojson.zip"
DIGEST = "20d8e38baf8ea958d149883bc9b8e10f72c703bfdc79cb655b4fe16534c2f003"

# Align names with the atlas profiles. Restrict each mapping to this source.
LABELS = {
    "Sumerian City-States": "Sumer",
    "Indus Valley Civilization": "Indus Valley civilization",
    "Early Dynastic Period of Egypt": "Early Dynastic Egypt",
    "Kingdom of Axum": "Aksum",
    "Kingdom of Kush": "Kush",
    "Carthage": "Carthaginian Empire",
    "Maurya Empire": "Mauryan Empire",
    "Eastern Roman Empire": "Byzantine Empire",
    "Mayan City-States": "Maya city-states",
    "Later Mayan City-States": "Maya city-states",
    "Great Seljuk Empire": "Seljuk Empire",
    "Kievan Rus'": "Kyivan Rus",
    "Aztec Triple Alliance": "Aztec Empire",
    "Chimu Empire": "Chimú",
    "Chimor": "Chimú",
    "Safavid Dynasty": "Safavid Empire",
    "Songhai Empire": "Songhai",
    "Union of Soviet Socialist Republics": "Soviet Union",
    "United States of America": "United States",
}


def label(name):
    return LABELS.get(name, name.replace(" Dynasty", " dynasty"))


def records(cache):
    archive = cache / "cliopatria-v0.2.2.zip"
    if not archive.exists():
        urlretrieve(CLIO, archive)
    if sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(f"Unexpected Cliopatria version in {archive}")
    # The pinned GeoJSON contains one feature per line. Avoid loading 177 MB
    # of nested coordinate lists into Python at once.
    with ZipFile(archive) as z, z.open("cliopatria.geojson") as data:
        for line in data:
            if line.startswith(b"{") and b'"properties"' in line:
                yield json.loads(line.rstrip(b",\n\r "))


# Reviewed country outlines only. These indicate national territory during
# civil conflicts, without attributing it to a single faction.
RECONSTRUCTIONS = {
    ("Mexico", 1913, 1919): (
        "General Huerta seized power in 1913. Rival governments claimed authority after his fall in 1914. Carranza led a provisional government before the adoption of the 1917 constitution.",
        "https://www.loc.gov/exhibits/mexican-revolution-and-the-united-states/timeline.html",
    ),
    ("Republic of El Salvador", 1979, 1991): (
        "A coup brought a civilian–military junta to power in 1979. A provisional president took office in 1982, followed by an elected president in 1984. The civil war continued.",
        "https://tile.loc.gov/storage-services/master/frd/frdcstdy/el/elsalvadorcountr00hagg/elsalvadorcountr00hagg.pdf#page=237",
    ),
}


def atlas_records(cache):
    # Keep each reconstruction separate so its provenance and date range
    # survive in the panel, chart and population series.
    edges = {}
    for f in records(cache):
        yield f
        p = f["properties"]
        if p["Type"] == "POLITY":
            for key in RECONSTRUCTIONS:
                name, first, last = key
                if p["Name"] != name:
                    continue
                if p["ToYear"] == first - 1:
                    edges[key, "before"] = f
                if p["FromYear"] == last + 1:
                    edges[key, "after"] = f
    for key, note in RECONSTRUCTIONS.items():
        name, first, last = key
        left, right = edges[key, "before"], edges[key, "after"]
        p, q = left["properties"], right["properties"]
        if any(
            p[k] != q[k] for k in ("Wikidata", "Wikipedia", "MemberOf", "SeshatID")
        ) or not shape(left["geometry"]).equals(shape(right["geometry"])):
            raise ValueError(f"Review reconstructed outline for {name}")
        yield dict(
            left, properties=dict(p, FromYear=first, ToYear=last), reconstruction=note
        )


def build(
    cache, write, polygons, project, path, overlap, sites, classic, current_names
):
    dates = set()
    rows = []
    totals = defaultdict(list)
    for f in atlas_records(cache):
        p = f["properties"]
        start, end = p["FromYear"], p["ToYear"] or -1
        dates.add(start)
        # Parenthesized names are aggregate geometries over their children.
        # Retain those associations on the child instead of double painting.
        if p["Type"] != "POLITY":
            continue
        if p["Name"].startswith("("):
            totals[label(p["Name"][1:-1])].append([start, end, round(p["Area"])])
            continue
        name = label(p["Name"])
        g = shape(f["geometry"])
        if not g.is_valid:
            g = make_valid(g)
        g = g.simplify(0.09)
        parts = sorted(polygons(g), key=lambda poly: -poly.area)
        main = parts[0]
        center = maximum_inscribed_circle(main, tolerance=0.12).coords[0]
        item = dict(
            name=name,
            start=start,
            end=end,
            point=project(*center),
            path=path(parts),
            size=round(main.area, 2),
            today=overlap(g),
            area=round(p["Area"]),
            wiki=p["Wikipedia"],
            qid=p["Wikidata"],
        )
        if "reconstruction" in f:
            item["reconstruction"] = f["reconstruction"]
        if p["SeshatID"]:
            item["seshat"] = p["SeshatID"]
        if p["MemberOf"]:
            item["groups"] = [
                label(n.removeprefix("(").removesuffix(")"))
                for n in p["MemberOf"].split(";")
            ]
        if name != p["Name"] and name.lower() != p["Name"].lower():
            item["original"] = p["Name"]
        rows.append(item)
    assert len(rows) == 11504 + len(RECONSTRUCTIONS) and len(dates) == 508
    years = sorted(dates | set(sites) | (set(classic) - {"present"}))
    spans = defaultdict(list)
    present = {}
    for item in rows:
        if item["end"] == 2024 and item["qid"] in current_names:
            country = current_names[item["qid"]]
            if country in present:
                raise ValueError(f"Ambiguous historical match for {country}")
            present[country] = item["name"]
        spans[item["name"]].append([item["start"], item["end"], item["area"]])
    for name, ranges in spans.items():
        ranges.sort()
        for (_, end, _), (start, _, _) in zip(ranges, ranges[1:]):
            if start <= end:
                raise ValueError(f"Ambiguous name {name} at {start}")
    # Each block owns every row active in its period. No earlier block
    # needs to be fetched to reconstruct a year, even on a deep link.
    blocks = years[::16]
    for i, start in enumerate(blocks):
        stop = blocks[i + 1] if i + 1 < len(blocks) else 2025
        block = [r for r in rows if r["start"] < stop and r["end"] >= start]
        write(f"maps/period-{start}.js", f'periods["{start}"]', block)
    write(
        "chronology.js",
        "const chronology",
        dict(
            blocks=blocks,
            years=years,
            spans=spans,
            present=present,
            totals=totals,
            sites={
                y: {n: project(*xy) for n, xy in points.items()}
                for y, points in sites.items()
            },
        ),
    )
    print(len(years), "historical dates,", len(spans), "names,", len(rows), "rows")
