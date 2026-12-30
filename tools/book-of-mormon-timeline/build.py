"""Build the Book of Mormon timeline page from events.py and template.html."""

import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

from events import EVENTS, KEEPERS

HERE = Path(__file__).parent
OUT = HERE / "../../data/z-pages/book-of-mormon-timeline/index.html"
BOOK_TITLE = "The Book of Mormon"
LINK = "https://ats.local/folio/#/block/{}"

LANES = "JMNZL"
KINDS = {
    "journey": "Journeys and settlements",
    "war": "Wars",
    "rule": "Kings, judges and laws",
    "word": "Prophets and preaching",
    "records": "Plates and records",
    "secret": "Secret oaths and robbers",
    "christ": "Signs and visits of Christ",
}
# First event of each part, in the order things happened.
ERAS = [
    ("tower", "The Jaredites", "The book gives their kings but no dates."),
    ("lehi-called", "Out of Jerusalem", "Counted from the year Lehi left."),
    ("separation", "Two peoples", "Nephi's small plates cover four centuries in a few pages."),
    ("zeniff", "Zeniff's colony and the last kings", "Three stories told one after another in Mosiah, set side by side here."),
    ("nehor", "The first judges", "A new count begins with Alma as chief judge."),
    ("zerahemnah", "Captain Moroni's wars", "Fourteen years fill most of the second half of Alma."),
    ("kishkumen", "Robbers, famine and a deadline", "Samuel gives them five years."),
    ("birth-sign", "From the sign to the storm", "The Nephites start counting again."),
    ("appears", "Christ's visit and one people", "Then almost two centuries pass quickly."),
    ("division", "The end of the Nephites", "Mormon and Moroni now tell their own story."),
]


def prose(text):
    """Escape text for HTML and set typographic apostrophes."""
    return html.escape(text, quote=False).replace("'", "’")


def fetch(base, path):
    with urllib.request.urlopen(base + path, timeout=60) as response:
        return json.load(response)


def load_verses(base):
    """Map 'Alma 2:29' to (block id, verse text without its number)."""
    book = next(b for b in fetch(base, "/books") if b["title"] == BOOK_TITLE)
    toc = {c["id"]: c["title"] for c in fetch(base, f"/books/{book['id']}/toc")}
    verses = {}
    for block in fetch(base, f"/books/{book['id']}/blocks"):
        match = re.match(r"(\d+) (.*)", block["text"], re.S)
        if match:
            ref = f"{toc[block['chapter_id']]}:{match[1]}"
            verses.setdefault(ref, (block["id"], match[2].strip()))
    return verses


def dates(event):
    """Return (years since Lehi, main label, second label, stated?)."""
    when, t = event["when"], event["t"]
    match = re.fullmatch(r"([LJS])(\d+)(?:-(\d+))?(\?)?", when)
    if not match:
        if t < 20 and "J" in event["people"]:
            return t, when, "no date given", False
        if event["sure"]:
            return t, when, f"about {600 - int(t)} BC", True
        return t, when, f"roughly {round((600 - t) / 10) * 10} BC, estimated", False
    cal, first, last, guess = match[1], int(match[2]), match[3], bool(match[4])
    last = int(last) if last else None
    if t is None:
        t = {"L": first, "J": 508.5 + first, "S": 599.5 + first}[cal]
    if cal == "L":
        main = f"{first} years after Lehi left"
        second = f"about {600 - first} BC"
        if guess:
            main = "About " + main
    elif cal == "J":
        bc = lambda n: 92 - n
        main = (f"Judges, years {first} to {last}" if last else
                f"Judges, about year {first}" if guess else f"Judges, year {first}")
        second = (f"about {bc(first)} to {bc(last)} BC" if last else
                  f"about {bc(first)} BC" if first < 92 else "about AD 1")
    else:
        main = (f"Years {first} to {last} from the sign" if last else
                f"About year {first} from the sign" if guess else
                f"Year {first} from the sign")
        second = f"about AD {first}" + (f" to {last}" if last else "")
    return t, main, second, not guess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folio", default="http://localhost:6868")
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    verses = load_verses(args.folio)
    problems, used = [], {}

    def link(ref, phrase, cls="v"):
        if ref not in verses:
            problems.append(f"no such verse: {ref}")
            return phrase
        block, text = verses[ref]
        used[ref] = text
        if args.audit:
            print(f"{phrase} <{ref}> {text}")
        return (f'<a class="{cls}" href="{LINK.format(block)}" data-r="{ref}" '
                f'target="_blank" rel="noopener">{phrase}</a>')

    rows = []
    for event in EVENTS:
        t, label, second, stated = dates(event)
        rows.append({**event, "t": t, "label": label, "second": second, "stated": stated})
    rows.sort(key=lambda row: row["t"])
    order = {row["id"]: i for i, row in enumerate(rows)}
    titles = {row["id"]: row["title"] for row in rows}
    if len(order) != len(rows):
        problems.append("duplicate event id")

    back = {}
    for row in rows:
        for kind in ("foretells", "later"):
            for target in row[kind]:
                if target not in order:
                    problems.append(f"no such event: {target}")
                back.setdefault(target, []).append((kind, row["id"]))

    def jump(target):
        return f'<a href="#{target}">{prose(titles.get(target, target))}</a>'

    apart, joined, split = (order[k] for k in ("separation", "all-converted", "division"))
    eras = {key: (name, note) for key, name, note in ERAS}
    items, data = [], []
    for i, row in enumerate(rows):
        people = row["people"]
        if set("NL") <= set(people) and i < apart:
            dots = [[2, "F"]]
        elif set("NL") <= set(people) and joined < i < split:
            dots = [[2, "O"]]
        else:
            dots = [[LANES.index(p), p] for p in people]
        refs = re.findall(r"\[\[.+?\|(.+?)\]\]", row["text"])
        body = re.sub(r"\[\[(.+?)\|(.+?)\]\]", lambda m: link(m[2], m[1]), prose(row["text"]))
        quote = ""
        if row["quote"]:
            ref, words = row["quote"]
            if words not in verses.get(ref, ("", ""))[1]:
                problems.append(f"quote not in {ref}: {words}")
            quote = (f"<blockquote>“{prose(words)}” "
                     f"{link(ref, ref, 'v cite')}</blockquote>")
        threads = []
        for kind, forward, backward in (("foretells", "Comes true in", "Foretold in"),
                                        ("later", "Picked up in", "Follows from")):
            if row[kind]:
                threads.append(f"{forward} " + ", ".join(map(jump, row[kind])))
            sources = [s for k, s in back.get(row["id"], []) if k == kind]
            if sources:
                threads.append(f"{backward} " + ", ".join(map(jump, sources)))
        thread = f'<p class="thread">{". ".join(threads)}.</p>' if threads else ""
        if row["id"] in eras:
            name, note = eras[row["id"]]
            items.append(f'<li class="era"><h2>{prose(name)}</h2>'
                         f"<p>{prose(note)}</p></li>")
        items.append(
            f'<li class="event" id="{row["id"]}"><p class="when"><b>{prose(row["label"])}</b> '
            f'<span>{row["second"]}</span></p><div class="what">'
            f'<h3>{prose(row["title"])}</h3><p>{body}</p>{quote}{thread}</div></li>')
        first = verses.get(refs[0], (0, ""))[0]
        data.append({
            "id": row["id"], "t": round(row["t"], 2), "p": people, "k": row["kind"],
            "dots": dots, "sure": row["stated"], "block": first,
            "book": refs[0].rsplit(" ", 1)[0],
            "to": row["foretells"] + row["later"],
        })

    keepers = [[a, b, name, note] for a, b, name, _, note in KEEPERS]
    keeper_list = "".join(
        f"<li>{link(ref, html.escape(name))}</li>" for _, _, name, ref, _ in KEEPERS)
    template = (HERE / "template.html").read_text(encoding="utf-8")
    template = re.sub(r"\[\[(.+?)\|(.+?)\]\]", lambda m: link(m[2], m[1]), template)
    script_json = lambda value: json.dumps(
        value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (template
            .replace("@KINDS@", "".join(f'<option value="{k}">{v}</option>' for k, v in KINDS.items()))
            .replace("@ITEMS@", "\n".join(items))
            .replace("@KEEPER_LIST@", keeper_list)
            .replace("@COUNT@", str(len(rows)))
            .replace("@EVENTS@", script_json(data))
            .replace("@KEEPERS@", script_json(keepers))
            .replace("@VERSES@", script_json(used)))
    if problems:
        sys.exit("\n".join(problems))
    OUT.write_text(page, encoding="utf-8")
    links = page.count('href="https://ats.local/folio/')
    print(f"{len(rows)} events, {links} links to {len(used)} verses, {len(page) // 1024} KB")


if __name__ == "__main__":
    main()
