"""Compute local population series from HYDE and UN WPP. Pass the atlas cache."""

import csv
import hashlib
import json
from pathlib import Path
from urllib.request import urlretrieve

import netCDF4
import numpy as np
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely import make_valid
from shapely.geometry import shape
import build
from cliopatria import RECONSTRUCTIONS, atlas_records, label

DATA = build.CACHE / "research/metrics"
DATA.mkdir(parents=True, exist_ok=True)
HYDE = "https://zenodo.org/api/records/23208896/files/population.nc/content"
UN = "https://ourworldindata.org/grapher/population-with-un-projections.csv"


def cached(name, url):
    p = DATA / name
    if not p.exists():
        urlretrieve(url, p)
    return p


def grids():
    source = cached("population.nc", HYDE)
    with source.open("rb") as f:
        if (
            hashlib.file_digest(f, "md5").hexdigest()
            != "3c2fbc318a7016a1cae8c35f81ce044d"
        ):
            raise ValueError("Unexpected HYDE release")
    with netCDF4.Dataset(source) as data:
        data.set_auto_mask(False)
        years = np.rint(data["time"][:] / 365).astype(int) + 1
        assert data["population"].shape == (126, 2160, 4320)
        assert data["lat"][0] > 89 and data["lon"][0] < -179 and years[-1] == 2023
        cache = DATA / "hyde33.npy"
        if not cache.exists():
            tmp = cache.with_suffix(".tmp")
            grid = np.lib.format.open_memmap(
                tmp, "w+", np.float32, data["population"].shape
            )
            for j, year in enumerate(years):
                grid[j] = np.maximum(0, data["population"][j])
                if j % 10 == 0:
                    print(year, grid[j].sum(dtype=float), flush=True)
            del grid
            tmp.replace(cache)
    return years, np.load(cache, mmap_mode="r")


def series(g, start, end):
    # Sum the same footprint on the adjacent grids before interpolating. A
    # border change starts an entirely new series, even within a grid interval.
    left = max(0, years.searchsorted(start, side="right") - 1)
    right = min(len(years) - 1, years.searchsorted(end))
    totals = np.zeros(right - left + 1)
    for poly in build.polygons(g):
        x, y, X, Y = poly.bounds
        x0, x1 = max(0, int((180 + x) * 12)), min(4320, int((180 + X) * 12) + 1)
        y0, y1 = max(0, int((90 - Y) * 12)), min(2160, int((90 - y) * 12) + 1)
        w, h = x1 - x0, y1 - y0
        if not w or not h or not poly.area:
            continue
        scale = 8 if poly.area < 1 else 3 if w * h < 50000 else 1
        transform = from_origin(
            x0 / 12 - 180, 90 - y0 / 12, 1 / (12 * scale), 1 / (12 * scale)
        )
        weights = rasterize(
            [poly], out_shape=(h * scale, w * scale), transform=transform, dtype="uint8"
        )
        if scale != 1:
            weights = weights.reshape(h, scale, w, scale).mean(
                axis=(1, 3), dtype=np.float32
            )
        for i in range(left, right + 1):
            totals[i - left] += np.sum(grid[i, y0:y1, x0:x1] * weights, dtype=float)
    return [int(years[left]), *[round(float(t), 1) for t in totals]]


def modern():
    countries = {}
    for row in csv.DictReader(cached("un.csv", UN).open()):
        if row["Code"] and 1950 <= int(row["Year"]) <= 2026:
            countries.setdefault(row["Code"], {})[int(row["Year"])] = round(
                float(row["Population"] or row["Population (Projected)"])
            )
    present = {}
    matching = {}
    for p, g in build.features("admin_0_countries"):
        name = build.ALIASES.get(p["ADMIN"], p["ADMIN"])
        if name == "Antarctica":
            continue
        iso = "OWID_KOS" if name == "Kosovo" else p["ISO_A3_EH"]
        if iso == "AUS" and name != "Australia":
            iso = None
        if iso in countries:
            present[name] = [countries[iso][2026], 2026]
            matching[p["WIKIDATAID"]] = (make_valid(g), countries[iso], name)
        else:
            present[name] = [int(p["POP_EST"]), int(p["POP_YEAR"])]
    return present, matching


def run():
    global years, grid
    years, grid = grids()
    present, matching = modern()
    for qid, target in build.COUNTRY_IDS.items():
        matching[qid] = matching[target]
    history = {}
    for i, f in enumerate(atlas_records(build.CACHE)):
        p = f["properties"]
        if p["Type"] != "POLITY" or p["Name"].startswith("("):
            continue
        name = label(p["Name"])
        start, end = p["FromYear"], p["ToYear"] or -1
        g = shape(f["geometry"])
        if not g.is_valid:
            g = make_valid(g)
        estimates = {}
        if end >= 1950 and p["Wikidata"] in matching:
            country, numbers, country_name = matching[p["Wikidata"]]
            # Tiny islands and archipelagos can disappear on one coastline.
            # Accept those when both maps identify the same modern country.
            if (max(g.area, country.area) < 1 and end == 2024) or g.intersection(
                country
            ).area > 0.82 * max(country.area, g.area):
                estimates["un"] = [numbers[y] for y in range(max(start, 1950), end + 1)]
        if start < 1950 or "un" not in estimates:
            estimates["grid"] = series(
                g, start, min(1950, end) if "un" in estimates else end
            )
        history.setdefault(name, {})[start] = estimates
        if i % 1000 == 0:
            print(i, name, flush=True)
    assert sum(map(len, history.values())) == 11504 + len(RECONSTRUCTIONS)
    island_data = {name: series for g, series, name in matching.values()}
    classic = {}
    for year in build.YEARS:
        if year == "present":
            continue
        classic[year] = {}
        for name, g, _ in build.geometries(year):
            key = "Wallis and Futuna" if name == "Wallis and Futuna Islands" else name
            if (
                year >= 1950
                and key in island_data
                and key
                in (
                    "Niue",
                    "Wallis and Futuna",
                    "Guam",
                    "Palau",
                    "Seychelles",
                    "Nauru",
                    "Tuvalu",
                    "Kiribati",
                    "Maldives",
                )
            ):
                classic[year][name] = {"un": [island_data[key][year]]}
                continue
            first, *values = series(g, year, year)
            pos = years.searchsorted(first)
            classic[year][name] = round(
                np.interp(year, years[pos : pos + len(values)], values)
            )
        print(year, len(classic[year]), flush=True)
    build.write(
        "populations.js",
        "const populations",
        dict(years=years.tolist(), history=history, classic=classic, present=present),
    )


if __name__ == "__main__":
    run()
