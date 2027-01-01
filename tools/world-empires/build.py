"""Rebuild the static atlas. Argument: persistent download cache outside the repo."""

import json
import cliopatria
import re
import sys
from pathlib import Path
from urllib.request import urlretrieve

from shapely import STRtree, make_valid, maximum_inscribed_circle
from shapely.geometry import shape
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parents[2] / "data/z-pages/world-empires"
CACHE = Path(sys.argv[1])
CACHE.mkdir(parents=True, exist_ok=True)
HISTORY = "https://raw.githubusercontent.com/aourednik/historical-basemaps/2bc211ee968eef5706857a171e68c199ae47c80f/"
EARTH = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_"
YEARS = [
    -3000,
    -2000,
    -1500,
    -1000,
    -700,
    -500,
    -400,
    -323,
    -300,
    -200,
    -1,
    100,
    200,
    400,
    600,
    800,
    1000,
    1100,
    1279,
    1300,
    1500,
    1530,
    1600,
    1700,
    1783,
    1815,
    1878,
    1900,
    1914,
    1938,
    1960,
    1994,
    2010,
    "present",
]

# Representative sites (longitude, latitude), never territorial proxies.
SITES = {
    -3200: {
        "Uruk": (45.64, 31.32),
        "Susa": (48.26, 32.19),
        "Hierakonpolis": (32.78, 25.1),
    },
    -2300: {
        "Akkadian Empire": (45.23, 32.13),
        "Old Kingdom of Egypt": (31.25, 29.85),
        "Indus Valley civilization": (68.14, 27.33),
        "Caral-Supe": (-77.52, -10.89),
    },
    720: {
        "Umayyad Caliphate": (36.3, 33.51),
        "Tang dynasty": (108.94, 34.26),
        "Byzantine Empire": (28.98, 41.01),
        "Maya city-states": (-89.62, 17.22),
        "Srivijaya": (104.76, -2.99),
        "Tibetan Empire": (91.12, 29.65),
    },
    1250: {
        "Mongol Empire": (102.84, 47.2),
        "Song dynasty": (120.16, 30.25),
        "Mali Empire": (-8, 12.5),
        "Khmer Empire": (103.87, 13.41),
        "Great Zimbabwe": (30.93, -20.27),
        "Delhi Sultanate": (77.21, 28.61),
        "Chimú": (-79.07, -8.11),
        "Holy Roman Empire": (8.68, 50.11),
    },
}
# Omit generalized subsistence zones and selected out-of-period assignments.
OMIT = re.compile(
    r"hunter|gather|foraging|pastoral|farmers|bison|shellfish|fishers|"
    r"fichers|taiga|culture|minor |^tribes|[?]|^unknown|^unclaimed|"
    r"^Sinic$|^Semites$|^city-states$|^Xia$|^Khoisan$|^Bantu|^Dravidians$|"
    r"^Siberians$|^Austronesians$|^Archaic |^state societies|^Lake ",
    re.I,
)
LIMITS = {
    "Ainu": (1100, 2100),
    "Saami": (-500, 2100),
    "Hurrian Kingdoms": (-2300, -1200),
    "Guanches": (1, 1500),
    "Wu": (-1000, -473),
    "Saba": (-1000, 300),
    "Cimerians": (-1000, -600),
    "Celtiberians": (-1000, 1),
    "Phrygians": (-1100, -500),
    "Arameans": (-1200, -600),
    "Afanasevo": (-3300, -2500),
    "Koreans": (-500, 2100),
    "Thai": (1, 2100),
    "Burmese": (500, 2100),
    "Tibetans": (1, 2100),
    "Minoan": (-3000, -1100),
    "Tibeto-Burmanese": (1, 2100),
    "Kerma": (-2500, -1500),
    "Aboriginal tribes": (1, 2100),
    "Aboriginal Tasmanians": (1, 2100),
    "Chinchoros": (-7000, -1500),
    "El Paraiso": (-2500, -1500),
    "Hittites": (-1650, -1180),
    "Kingdom of David and Solomon": (-1050, -930),
    "Urartu": (-860, -590),
    "Greek city-states": (-1000, 100),
    "Zhoa": (-1046, -256),
    "Merina Kingdom": (1540, 1897),
    "Teotihuacan": (1, 650),
    "Huari Empire": (600, 1000),
    "Tiahuanaco Empire": (500, 1000),
    "Mali": (1230, 2020),
    "Toltec Empire": (900, 1170),
    "Great Zimbabwe": (1100, 1500),
    "Tuʻi Tonga Empire": (950, 1865),
    "Inca Empire": (1430, 1572),
    "Chola Empire": (850, 1279),
    "Norte Chico": (-3000, -1800),
    "Kingdom of Sukhotai": (1238, 1438),
    "Kushan Empire": (1, 375),
    "Hunnic Empire": (370, 470),
    "Aceh": (1496, 1904),
}
ALIASES = {
    "Saami": "Sámi",
    "Cimerians": "Cimmerians",
    "Chavin": "Chavín",
    "Turcik tribes": "Turkic peoples",
    "Carthage": "Carthaginian Empire",
    "Huari Empire": "Wari Empire",
    "Ur": "Sumer",
    "Norte Chico": "Caral-Supe",
    "Indus valley civilization": "Indus Valley civilization",
    "Han": "Han dynasty",
    "Han Empire": "Han dynasty",
    "Zhoa": "Zhou states",
    "Empire of Alexander": "Alexander’s empire",
    "Rome": "Roman Republic",
    "Parthia": "Parthian Empire",
    "Axum": "Aksum",
    "Meroe": "Kush",
    "Eastern Roman Empire": "Byzantine Empire",
    "Kievan Rus": "Kyivan Rus",
    "Maya chiefdoms and states": "Maya city-states",
    "Maya states": "Maya city-states",
    "Tang Empire": "Tang dynasty",
    "Song Empire": "Song dynasty",
    "Sui Empire": "Sui dynasty",
    "Great Khanate": "Yuan dynasty",
    "Khanate of the Golden Horde": "Golden Horde",
    "Mamluke Sultanate": "Mamluk Sultanate",
    "Sultanate of Delhi": "Delhi Sultanate",
    "Srivijaya Empire": "Srivijaya",
    "Chimú Empire": "Chimú",
    "Ming Chinese Empire": "Ming dynasty",
    "Manchu Empire": "Qing dynasty",
    "Qing Empire": "Qing dynasty",
    "Britany": "Brittany",
    "United States of America": "United States",
    "USSR": "Soviet Union",
    "United Kingdom of Great Britain and Ireland": "United Kingdom",
    "Anasazi": "Ancestral Puebloans",
    "Satavahanihara": "Satavahana dynasty",
}


def historical_name(name, year):
    if not name or OMIT.search(name):
        return None
    start, end = LIMITS.get(name, (-4000, 2100))
    if not start <= year <= end:
        return None
    if name == "Georgia" and year == 1000:
        return "Kingdom of Georgia"
    if name == "Austrian Empire" and year < 1804:
        return "Habsburg monarchy"
    if name == "Germany" and year in (1878, 1900):
        return "German Empire"
    if name == "Benin" and year < 1897:
        return "Kingdom of Benin"
    if name == "Benin" and year in (1900, 1960):
        return "Dahomey"
    if name == "Kush" and year >= 400:
        return "Nubia"
    if name == "Chagatai Khanate" and year == 1500:
        return None
    if name == "Egypt" and year <= -1500:
        return {
            -3000: "Early Dynastic Egypt",
            -2000: "Middle Kingdom of Egypt",
            -1500: "New Kingdom of Egypt",
        }[year]
    if name == "Assyria" and year == -700:
        return "Assyrian heartland"
    if name == "Persia" and year == 400:
        return "Sasanian Empire"
    if name in ("Empire of Ghana", "Ghana") and year < 1500:
        return "Ghana Empire" if year >= 600 else None
    if name == "Mali" and year < 1600:
        return "Mali Empire"
    if name == "Manchu Empire" and year == 1914:
        return "Republic of China"
    if name == "Songhai" and year > 1591:
        return "Songhai region"
    if name == "Mesopotamia (GB)" and year == 1938:
        return "Iraq"
    if name == "Zaire" and year != 1994:
        return "Democratic Republic of the Congo"
    if name == "United Kingdom" and year == 1783:
        return "Great Britain"
    return ALIASES.get(name, name)


def features(stem):
    file = CACHE / (stem + ".geojson")
    if not file.exists():
        prefix = HISTORY + "geojson/" if stem.startswith("world_") else EARTH
        urlretrieve(prefix + file.name, file)
    for f in json.loads(file.read_text())["features"]:
        if f["geometry"]:
            yield f["properties"], shape(f["geometry"])


def polygons(g):
    if g.geom_type == "Polygon":
        yield g
    elif hasattr(g, "geoms"):
        for part in g.geoms:
            yield from polygons(part)


def project(lon, lat):
    return [round(10 * lon), round(-12 * lat)]


def path(parts):
    rings = []
    for p in parts:
        for ring in [p.exterior, *p.interiors]:
            points = list(
                dict.fromkeys(tuple(project(x, y)) for x, y, *_ in ring.coords)
            )
            if len(points) >= 3:
                rings.append("M" + " ".join(f"{x},{y}" for x, y in points) + "Z")
    return "".join(rings)


def write(file, variable, data):
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (OUT / file).write_text(f"{variable} = {payload};\n")


def countries():
    capitals = {}
    for p, _ in features("populated_places"):
        if p["ADM0CAP"] or p["FEATURECLA"] == "Admin-0 capital":
            capitals.setdefault(p["ADM0_A3"], []).append(" ".join(p["NAME"].split()))
    for p, g in features("admin_0_countries"):
        if p["ADMIN"] == "Antarctica":
            continue
        yield (
            ALIASES.get(p["ADMIN"], p["ADMIN"]),
            g,
            {
                "region": p["SUBREGION"],
                "type": p["TYPE"],
                "capital": ", ".join(capitals.get(p["ADM0_A3"], [])),
                "formal": p["FORMAL_EN"],
                "sovereign": p["SOVEREIGNT"],
            },
        )


modern = list(countries())
tree = STRtree([make_valid(g) for _, g, _ in modern])

# The primary series uses regime IDs for these four current countries.
COUNTRY_IDS = {
    "Q200686": "Q142",
    "Q187830": "Q40",
    "Q17765809": "Q41",
    "Q5306909": "Q27",
}


def overlap(g):
    # Largest intersections in map space, for orientation only.
    hits = []
    for i in tree.query(g):
        area = g.intersection(tree.geometries[i]).area
        if area > g.area * 0.005:
            hits.append((area, modern[i][0]))
    return [name for _, name in sorted(hits, reverse=True)[:6]]


def geometries(year):
    groups = {}
    if year == "present":
        for n, g, facts in modern:
            groups[n] = ([g], facts)
    else:
        for p, g in features(f"world_{str(year).replace('-', 'bc')}"):
            original = (p["NAME"] or "").strip()
            n = historical_name(original, year)
            if not n:
                continue
            parts, facts = groups.setdefault(n, ([], {}))
            parts.append(g)
            parent = (p.get("SUBJECTO") or "").strip()
            if year == 1938 and n == "Iraq":
                parent = ""
            if (
                year >= 1530
                and parent
                and parent != original
                and not parent.isdigit()
                and not OMIT.search(parent)
            ):
                parent = ALIASES.get(parent, parent)
                if parent != n:
                    facts["parent"] = parent
    if year in (1994, 2010):
        # These files contain a tiny sliver in place of the Swiss polygon.
        groups["Switzerland"] = (
            [next(g for n, g, _ in modern if n == "Switzerland")],
            {},
        )
    for n, (group, facts) in groups.items():
        g = unary_union([p for geom in group for p in polygons(make_valid(geom))])
        if g.is_empty:
            continue
        yield n, g, facts


def layer(year):
    result = {}
    for n, g, facts in geometries(year):
        if year != "present":
            facts["today"] = overlap(g)
        parts = sorted(polygons(g.simplify(0.13)), key=lambda p: -p.area)
        main = parts[0]
        center = maximum_inscribed_circle(main, tolerance=0.16).coords[0]
        result[n] = dict(
            facts, point=project(*center), size=round(main.area, 2), path=path(parts)
        )
    return result


if __name__ == "__main__":
    (OUT / "maps").mkdir(exist_ok=True)
    urlretrieve(HISTORY + "LICENSE", OUT / "maps/LICENSE.txt")
    land = [
        p
        for _, g in features("land")
        for p in polygons(g.simplify(0.16))
        if p.bounds[3] > -61
    ]
    rivers = []
    for properties, river in features("rivers_lake_centerlines"):
        if properties["scalerank"] <= 4:
            simplified = river.simplify(0.075)
            for line in getattr(simplified, "geoms", [simplified]):
                points = [project(*xy) for xy in line.coords]
                rivers.append("M" + " ".join(f"{x},{y}" for x, y in points))
    catalog = {}
    for year in YEARS:
        data = layer(year)
        print(year, len(data), flush=True)
        catalog[year] = list(data)
        write(f"maps/{year}.js", f'maps["{year}"]', data)
    write(
        "atlas.js",
        "const atlas",
        dict(years=YEARS, names=catalog, land=path(land), rivers="".join(rivers)),
    )

    # Overlap examples need only a generalized coastline for the denser series.
    tree = STRtree([make_valid(g.simplify(0.09)) for _, g, _ in modern])
    current_names = {
        p["WIKIDATAID"]: ALIASES.get(p["ADMIN"], p["ADMIN"])
        for p, _ in features("admin_0_countries")
        if p["WIKIDATAID"]
    }
    for regime, country in COUNTRY_IDS.items():
        current_names[regime] = current_names[country]
    cliopatria.build(
        CACHE, write, polygons, project, path, overlap, SITES, catalog, current_names
    )
