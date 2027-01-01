"""Build the offline, attributed atlas introductions from the reviewed title list."""

import csv
import json
from pathlib import Path
import re
import sys

from fetch_leads import fetch

HERE = Path(__file__).resolve().parent
PAGE = HERE.parents[1] / "data/z-pages/world-empires"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"


# Repairs for broken or incomplete opening sentences in the plain-text extracts.
CORRECTIONS = {
    "Djerait": [("of the Northern Territory", "of the Northern Territory.")],
    "Eyak": [("are an Alaska Native", ") are an Alaska Native")],
    "Dutch East India Company": [("; commonly known as", "), commonly known as")],
    "Mahameghavahana dynasty": [
        (
            "2nd or 1st century BC to early 4th century CE)",
            "(2nd or 1st century BC to early 4th century CE)",
        ),
        ("In the first century B.C. conquered Kalinga and Kosala.", ""),
    ],
    "Kosala": [("was one of the Mahajanapadas", ") was one of the Mahajanapadas")],
    "County of Burgundy": [("Burgundiae);", "Burgundiae;")],
    "Paphlagonia": [("Paflagonía was", "Paflagonía) was")],
    "Shoshone": [
        (
            "with four large cultural/linguistic divisions:",
            "with four major cultural and linguistic divisions.",
        )
    ],
    "Bindal people": [("state of Queensland", "state of Queensland.")],
    "Australian Indian Ocean Territories": [
        (
            "under Australian sovereignty:",
            "under Australian sovereignty, Christmas Island and the Cocos (Keeling) Islands.",
        )
    ],
}


def clean(text):
    # TextExtracts can leave empty pronunciation guides and nested transliterations.
    def parenthesis(m):
        value = m[1]
        if (
            not value
            or len(value) > 95
            or value.startswith((" ", ","))
            or re.search(
                r"[:əʊɒʌʃˈˌ]|pronun|pronoun|romanized|listen|lit\. |see |\b[A-Z]{2,}-",
                value,
            )
        ):
            return ""
        return m[0]

    # Strip nested material only when a whole parenthetical is removed.
    text = re.sub(r"\[[^\]]{0,100}\]", "", text)
    text = re.sub(r"\(((?:[^()]|\([^()]*\))*)\)", parenthesis, text)
    text = re.sub(r"\s+([,.])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r",? +;", ";", text).replace("Massaesylii; were", "Massaesylii were")
    return " ".join(text.split())


def sentences(text):
    text = re.sub(r"(?<![.!?:\n])\s*\n(?!\n)", " ", text)
    for line in text.splitlines():
        line = clean(line)
        if not line or re.match(
            r"[=•*]|(?:See also|Main article|Further information)", line
        ):
            continue
        start = 0
        for match in re.finditer(r'[.!?][”"’]?(?=\s+[“"‘A-Z0-9À-Þ]|$)', line):
            fragment = line[start : match.end()].strip()
            if re.search(
                r"\b(?:[A-Z]|St|Mt|Dr|Mr|Mrs|Prof|ca|c|r|fl|b|d|e\.g|i\.e|vs|v|No)\.$",
                fragment,
            ) and match.end() < len(line):
                continue
            if fragment.count("(") != fragment.count(")") or fragment.count('"') % 2:
                continue
            if len(fragment) > 12 and not re.search(
                r"\[|\]|\{\{|\}\}|\.\.\.|\bis a list of\b", fragment
            ):
                yield fragment
            start = match.end()


def paragraphs(page, extra=None):
    intro = page["extract"]
    for before, after in CORRECTIONS.get(page["title"], []):
        intro = intro.replace(before, after)
    lines = list(sentences(intro))
    if extra:
        # Only use complete prose from relevant sections, never lists or captions.
        blocks = re.split(r"\n==+\s*([^=\n]+?)\s*==+\n", extra["extract"])
        for category in (
            "history|origins?|background|country|territory|location|geography|early history|capital|foundation|founding|establishment|the republic|prehistory|conquest of the tihama|background and founding|imperial free city and the hanseatic league",
            "culture|society|language|name|etymology",
        ):
            for heading, body in zip(blocks[1::2], blocks[2::2]):
                if re.fullmatch(category, heading, re.I):
                    lines.extend(sentences(body))
    chosen = []
    words = 0
    for sentence in lines:
        size = len(sentence.split())
        if words >= 100 or (words >= 48 and words + size > 142):
            break
        if size > 155 or sentence in chosen:
            continue
        chosen.append(sentence)
        words += size
    if not chosen:
        return []
    if words < 66 or len(chosen) == 1:
        return [" ".join(chosen)]
    split = min(
        range(1, len(chosen)),
        key=lambda i: abs(len(" ".join(chosen[:i])) - len(" ".join(chosen[i:]))),
    )
    return [" ".join(chosen[:split]), " ".join(chosen[split:])]


# Cliopatria points several different states to the same article. These
# sentences adapt the division table in that article (revision 1378044456).
KINGDOMS = {
    "Changshan": "Zhang Er, a former minister of Zhao, received Changshan in what is now central Hebei. He later sided with Liu Bang.",
    "Dai": "Zhao Xie, a member of the royal family of Zhao, was assigned Dai, a territory spanning parts of present-day northern Shanxi and northwestern Hebei.",
    "Hán": "Han Cheng belonged to the royal family of the former state of Hán. His kingdom lay in southwestern Henan. Xiang Yu later had him killed.",
    "Jiujiang": "Ying Bu, a general from Chu, ruled Jiujiang in central and southern Anhui. He later changed sides and joined Liu Bang.",
    "Kingdom of Henan": "Shen Yang, an official from Zhao, received the kingdom of Henan. Its territory lay in the northwest of the much larger modern province of the same name.",
    "Liaodong": "Han Guang, a member of the royal house of Yan, was assigned Liaodong in southern Liaoning. His former general Zang Tu received Yan itself.",
    "Linjiang": "Gong Ao, a general from Chu, became king of Linjiang. His lands extended across parts of what are now western Hubei and northern Hunan.",
    "Sai": "Sima Xin, a general who had served the Qin dynasty, received Sai in northeastern Shaanxi. Liu Bang defeated him in the struggle that followed.",
    "Wei": "Wei Bao, a member of the old royal house of Wei, received Western Wei in what is now southern Shanxi. Liu Bang later defeated him.",
    "Western Chu": "Xiang Yu took Western Chu for himself. His lands included much of the lower Yangtze region. His principal rival, Liu Bang, eventually defeated him and established the Han dynasty.",
    "Yan": "Zang Tu, a general from Yan, received the kingdom of Yan. His territory included northern Hebei and the sites of present-day Beijing and Tianjin.",
    "Yin": "Sima Ang, a general from Zhao, became king of Yin. His territory spanned northern Henan and southern Hebei, and he later sided with Liu Bang.",
    "Yong": "Zhang Han, a former Qin general, received Yong in central Shaanxi and eastern Gansu. His former comrades held the neighboring states of Sai and Di.",
}


def build(cache):
    with (HERE / "summary-links.tsv").open() as f:
        links = list(csv.DictReader(f, delimiter="\t"))
    titles = {row["article"] for row in links}
    pages = fetch(titles, cache / "cache.json")
    short = [t for t in titles if len(pages[t]["extract"].split()) < 46]
    extra = fetch(short, cache / "full.json", extended=True)
    articles = []
    index = {}
    for title in sorted(titles):
        page = pages[title]
        if page["title"] != title or "disambiguation" in page.get("pageprops", {}):
            raise ValueError(f"Recheck article match for {title}")
        extended = extra[title] if title in short else None
        if extended and extended["lastrevid"] != page["lastrevid"]:
            raise ValueError(f"Revision changed while fetching {title}")
        text = paragraphs(page, extended)
        if not text:
            raise ValueError(f"No complete paragraph for {title}")
        index[title] = len(articles)
        articles.append([title, page["lastrevid"], *text])
    result = {"articles": articles}
    for row in links:
        group = result.setdefault(row["layer"], {})
        key = row["key"]
        value = index[row["article"]]
        name = key.partition("|")[0]
        if row["article"] == "Eighteen Kingdoms" and name in KINGDOMS:
            title, revision, context, *_ = articles[value]
            if revision != 1378044456:
                raise ValueError("Review the Eighteen Kingdoms division table")
            value = len(articles)
            articles.append([title, revision, KINGDOMS[name], context])
        if row["layer"] == "classic":
            group.setdefault(key, []).append([int(row["through"]), value])
        else:
            if key in group:
                raise ValueError(key)
            group[key] = value
    for choices in result["classic"].values():
        choices.sort()
    data = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    (PAGE / "summaries.js").write_text(
        f"// Abridged and adapted from English Wikipedia contributors, CC BY-SA 4.0, {LICENSE}\n"
        "// Sources by revision ID at https://en.wikipedia.org/w/index.php?oldid=ID\n"
        f"const summaries = {data};\n"
    )
    print(len(links), "matches,", len(articles), "articles")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
