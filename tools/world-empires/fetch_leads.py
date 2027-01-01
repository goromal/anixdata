"""Cache English Wikipedia introductions outside the site for summaries.py."""

import json
from pathlib import Path
import subprocess
import time
from urllib.parse import urlencode


def fetch(titles, path, *, extended=False):
    cache = json.loads(path.read_text()) if path.exists() else {}
    needed = sorted(set(titles) - cache.keys() - {""})
    size = 1 if extended else 20
    for offset in range(0, len(needed), size):
        batch = needed[offset : offset + size]
        params = dict(
            action="query",
            format="json",
            formatversion=2,
            redirects=1,
            prop="extracts|pageprops|info",
            ppprop="wikibase_item|disambiguation",
            explaintext=1,
            exintro=1,
            exlimit=20,
            titles="|".join(batch),
        )
        if extended:
            del params["exintro"]
            params.update(exchars=1200, exlimit=1)
        url = "https://en.wikipedia.org/w/api.php?" + urlencode(params)
        for delay in (5, 15, 60, 120):
            try:
                response = subprocess.check_output(
                    [
                        "curl",
                        "-fsSL",
                        "--max-time",
                        "50",
                        "--retry",
                        "2",
                        "-A",
                        "WorldEmpiresAtlas/1.0 (https://github.com/goromal/anixdata)",
                        url,
                    ]
                )
                query = json.loads(response)["query"]
                break
            except (subprocess.CalledProcessError, KeyError, ValueError) as error:
                print(error, flush=True)
                time.sleep(delay)
        else:
            raise RuntimeError(batch)
        changes = {
            row["from"]: row
            for key in ("normalized", "redirects")
            for row in query.get(key, [])
        }
        pages = {p["title"]: p for p in query["pages"]}
        for title in batch:
            key = title
            section = None
            for _ in range(5):
                if key not in changes:
                    break
                section = changes[key].get("tofragment", section)
                key = changes[key]["to"]
            if key in pages:
                row = pages[key]
                cache[title] = {
                    k: row[k]
                    for k in ("title", "pageprops", "lastrevid", "extract")
                    if k in row
                }
                if section:
                    cache[title]["section"] = section
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache, ensure_ascii=False))
        tmp.replace(path)
        print(offset + len(batch), len(needed), len(cache), flush=True)
        time.sleep(0.35 if extended else 0.6)
    return cache
