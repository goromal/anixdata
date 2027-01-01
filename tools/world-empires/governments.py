"""Compile the government legend and dated classifications. See README for sources."""

import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import urlencode
from fetch_leads import fetch

PAGE = Path(__file__).resolve().parents[2] / "data/z-pages/world-empires"


def read(file):
    return json.loads((PAGE / (file + ".js")).read_text().split(" = ", 1)[1][:-2])


def statements(ids, prop, cache):
    path = cache / (prop + ".json")
    result = json.loads(path.read_text()) if path.exists() else {}
    missing = sorted(ids - result.keys())
    for i in range(0, len(missing), 100):
        batch = missing[i : i + 100]
        query = """SELECT ?i ?value ?valueLabel ?a ?b ?y WHERE {
          VALUES ?i { %s }
          ?i p:%s ?st. ?st ps:%s ?value.
          FILTER NOT EXISTS { ?st wikibase:rank wikibase:DeprecatedRank }
          OPTIONAL { ?st pq:P580 ?a. } OPTIONAL { ?st pq:P582 ?b. }
          OPTIONAL { ?st pq:P585 ?y. }
          SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
        }""" % (
            " ".join("wd:" + k for k in batch),
            prop,
            prop,
        )
        url = "https://query.wikidata.org/sparql?" + urlencode(
            dict(format="json", query=query)
        )
        data = json.loads(
            subprocess.check_output(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--max-time",
                    "90",
                    "-A",
                    "WorldEmpiresAtlas/1.0 (https://github.com/goromal/anixdata)",
                    url,
                ]
            )
        )
        for k in batch:
            result[k] = []
        for row in data["results"]["bindings"]:
            item = {k: v["value"].split("/")[-1] for k, v in row.items()}
            result[item.pop("i")].append(item)
        path.write_text(json.dumps(result))
        time.sleep(1)
    return result


# Formal institutions and major exceptions. Years use the end of a transition
# year as a convention. These rules take priority over undated modern claims.
# M monarchy, C constitutional, R republic, P single party, A military,
# T religious government, L league, D dependency, U multiple polities,
# V rival governments, ? unclear.
RULES = {}


def rule(names, *periods):
    for name in names.split("|"):
        RULES[name] = periods


rule(
    "Sumer|Maya city-states|Greek City-States|Greek city-states|Mahajanapadas|Zhou states|Hindu kingdoms|Mesoamerican city-states and chiefdoms|Hindu states|Warring States Japan|Japan (Warring States)|Hindu kingdoms and republics|Andean states and chiefdoms|Rajput kingdoms|Rajput Clans and Small States|Scandinavian minor kingdoms|Upper Egypt|Lower Egypt",
    (-4000, "U"),
)
rule(
    "Uruk|Susa|Hierakonpolis|Caral-Supe|Indus Valley civilization|Olmec|Olmec Civilization|Teotihuacan|Minoan|Canaan",
    (-4000, "?"),
)
rule(
    "Great Zimbabwe|Mali Empire|Mongol Empire|Achaemenid Empire|Roman Empire|Western Roman Empire|Byzantine Empire|Holy Roman Empire|Akkadian Empire|Hittites|Aksum|Kush|Songhai|Early Dynastic Egypt|Assyria|Assyrian heartland|Babylonia|Elam|Phrygia|Urartu|Goryeo|Majapahit|Srivijaya|Chimú|Macedonian Empire|Alexander’s empire|Northern Song|Southern Song|Asuka Japan|Nara Japan|Heian Japan|Khmer Empire|Inca Empire|Ghana Empire|Ethiopian Empire|Zhou dynasty|Han dynasty|Zhou|Khazaria|Kingdom of Denmark|Franks|Kingdom of the Franks",
    (-4000, "M"),
)
rule(
    "Aztec Empire|Boeotian League|Athenian Coalition|Old Swiss Confederacy|Haudenosaunee|Iroquois|German Confederation|Aro Confederacy",
    (-4000, "L"),
)
rule(
    "Switzerland|Swiss Confederation",
    (-4000, "L"),
    (1798, "R"),
    (1803, "L"),
    (1848, "R"),
)
rule(
    "Roman Republic|Carthaginian Empire|Dutch Republic|Commonwealth of England|United States|Free French|French Directory|French Consulate",
    (-4000, "R"),
)
rule(
    "Papal States|Vatican|Tibetan Ganden Phodrang|Islamic Republic of Iran|Imamate of Yemen|Teutonic Order|Teutonic Knights",
    (-4000, "T"),
)
rule("Ottoman Empire", (-4000, "M"), (1876, "C"), (1878, "M"), (1908, "C"), (1922, "?"))
# Library of Congress histories linked in cliopatria.RECONSTRUCTIONS.
# Huerta, rival governments, then Carranza. El Salvador had a mixed junta.
rule("Mexico", (1913, "A"), (1914, "V"), (1915, "R"))
rule("Republic of El Salvador|El Salvador", (1979, "A"), (1982, "R"))
rule("Kingdom of England|England", (-4000, "M"), (1649, "R"), (1660, "M"), (1689, "C"))
rule(
    "Kingdom of Great Britain|United Kingdom|Great Britain|British Empire|Austria-Hungary|Austria Hungary|Austro-Hungarian Empire|Kingdom of Belgium|Empire of Brazil|Kingdom of Italy|Kingdom of Yugoslavia|Bourbon Kingdom of France|German Empire|British dominions",
    (1, "C"),
)
rule(
    "France|Kingdom of France|French Empire",
    (-4000, "M"),
    (1791, "C"),
    (1792, "R"),
    (1804, "M"),
    (1814, "C"),
    (1848, "R"),
    (1852, "M"),
    (1870, "R"),
    (1940, "?"),
    (1944, "R"),
)
rule("First French Empire|Second French Empire", (1, "M"))
rule(
    "Spain|Kingdom of Spain|Spanish Empire",
    (1, "M"),
    (1812, "C"),
    (1814, "M"),
    (1820, "C"),
    (1823, "M"),
    (1834, "C"),
    (1873, "R"),
    (1874, "C"),
    (1931, "R"),
    (1939, "A"),
    (1975, "M"),
    (1978, "C"),
)
rule(
    "Kingdom of Portugal|Portugal|Portuguese Empire",
    (1, "M"),
    (1822, "C"),
    (1823, "M"),
    (1826, "C"),
    (1828, "M"),
    (1834, "C"),
    (1910, "R"),
    (1926, "A"),
    (1933, "R"),
)
rule("Denmark|Kingdom of Prussia|Duchy of Prussia", (1, "M"), (1849, "C"))
rule("Sweden|Kingdom of Sweden", (1, "M"), (1809, "C"))
rule("Kingdom of Norway|Norway", (1, "M"), (1814, "C"))
rule("Netherlands", (1, "R"), (1806, "C"), (1810, "D"), (1814, "C"))
rule(
    "Japan|Empire of Japan|Imperial Japan",
    (1, "M"),
    (1192, "A"),
    (1333, "M"),
    (1336, "A"),
    (1573, "U"),
    (1603, "A"),
    (1868, "M"),
    (1890, "C"),
)
rule(
    "Russia|Russian Empire",
    (1, "M"),
    (1906, "C"),
    (1917, "R"),
    (1918, "P"),
    (1991, "R"),
)
rule(
    "Soviet Union|German Democratic Republic|East Germany|Nazi Germany|People's Republic of China|Communist Cuba|Mongolian People's Republic|Democratic People's Republic of Korea|Korea, Democratic People's Republic of|North Korea|State of Eritrea|Eritrea|Socialist Federal Republic of Yugoslavia|Republics of the Soviet Union",
    (1, "P"),
)
rule("China", (1, "M"), (1912, "R"), (1949, "P"))

rule("Tibet", (1, "M"), (1642, "T"), (1951, "D"))
rule("Iran|Persia", (1, "M"), (1906, "C"), (1979, "T"))
rule("Egypt", (-4000, "M"), (1517, "D"), (1922, "C"), (1953, "R"))
rule(
    "Ethiopia",
    (1, "M"),
    (1931, "C"),
    (1936, "D"),
    (1941, "C"),
    (1974, "A"),
    (1987, "P"),
    (1991, "R"),
)
rule(
    "Brazil|Brazilian Republic|Federated Republic of Brazil",
    (1, "D"),
    (1822, "C"),
    (1889, "R"),
    (1964, "A"),
    (1985, "R"),
)
rule("India", (1, "D"), (1947, "C"), (1950, "R"))
rule(
    "British Raj|British Colonial Empire|French Africa|Portuguese Colonies|New France|British East India Company|Dutch East India Company|British Overseas Territories|British Africa|German Africa|French India|French Indochina|Dutch East Indies|United States Virgin Islands|Ceylon (Dutch)|French Algeria",
    (1, "D"),
)
rule(
    "Afghanistan",
    (1, "M"),
    (1964, "C"),
    (1973, "R"),
    (1978, "P"),
    (1992, "R"),
    (1996, "T"),
    (2001, "R"),
    (2021, "T"),
)
rule(
    "Republic of Mali|Mali",
    (1, "M"),
    (1960, "R"),
    (1968, "A"),
    (1979, "P"),
    (1991, "A"),
    (1992, "R"),
    (2012, "A"),
    (2013, "R"),
    (2020, "A"),
)
rule(
    "Myanmar|Union of Myanmar|Burma",
    (1, "M"),
    (1886, "D"),
    (1948, "R"),
    (1962, "A"),
    (1974, "P"),
    (1988, "A"),
    (2011, "R"),
    (2021, "A"),
)
rule("Cuba", (1, "D"), (1902, "R"), (1965, "P"))
rule("Kingdom of Nepal|Nepal", (1, "M"), (1990, "C"), (2008, "R"))
rule(
    "Germany", (1, "M"), (1871, "C"), (1918, "R"), (1933, "P"), (1945, "D"), (1949, "R")
)
rule("Argentina|Argentine Republic", (1, "R"), (1976, "A"), (1983, "R"))
rule("Chile|Republic of Chile", (1, "R"), (1973, "A"), (1990, "R"))
rule(
    "Republic of Korea|South Korea",
    (1948, "R"),
    (1961, "A"),
    (1963, "R"),
    (1980, "A"),
    (1981, "R"),
)
rule(
    "Francoist Spain|Tokugawa shogunate|Kamakura shogunate|Ashikaga shogunate|Shogun Japan (Kamakura)",
    (1, "A"),
)
rule("Vietnam", (1, "M"), (1887, "D"), (1945, "?"), (1976, "P"))
rule("Laos", (1, "M"), (1893, "D"), (1953, "C"), (1975, "P"))
rule("Canada", (1, "D"), (1867, "C"))
rule("Australia", (1, "D"), (1901, "C"))
rule("New Zealand", (1, "D"), (1907, "C"))
rule(
    "Cambodia",
    (1, "M"),
    (1863, "D"),
    (1953, "C"),
    (1970, "R"),
    (1975, "P"),
    (1993, "C"),
)

rule(
    "Old Kingdom of Norway|Crown of Aragon|Kingdom of Majorca|Mataram Sultanate|Empire of Kanem|Chola Empire|Early Cholas|Early Pandyas|Nabataeans|Indo-Scythians|Lazica|Anurādhapura|Haripuñjaya|Texcoco|Singhasari|Capetian House of Anjou|Third Saudi State|House of Savoy|Neo-Assyrian Empire|Neo-Babylonian Empire|Nanda Empire|Shunga Empire|Palmyrene Empire|Hunnic Empire|Harsha's Empire|First Bulgarian Empire|Pala Empire|Ghaznavid Empire|Western Chalukya Empire|North Sea Empire|Second Bulgarian Empire|Sosso Empire|Khwarezmid Empire|Bornu Empire|Oyo Empire|Wadai Empire|Bamana Empire|Hyksos|Lydia|Assyrian Egypt|Nanyue|Mauretania|Cao Wei|Eastern Wu|Scythia|Huns|Zhongshan|Janapada of Kosala|Janapada of Vatsa|Janapada of Gandhāra|Janapada of Pañcāla|Janapada of Cedī|Janapada of Matsya|Janapada of Aśmaka|Jin|Song|Teng|Chen|Wey|Cao|Zheng|Cai|Zhu|Yan|Xu|Wei|Zhao|Han|Minaeans|Qataban|Wusun",
    (-4000, "M"),
)
rule(
    "New Hebrides|Italian Africa|Territory of Papua and New Guinea|English Colonial Empire|First French colonial empire|Sint Maarten|Aruba|Curaçao",
    (1, "D"),
)
rule("Massina Empire", (1, "T"))
rule(
    "Janapada of Malla|Éire|Icelandic Commonwealth|Commonwealth of Dominica|Vanuatu|Mongolia|Equatorial Guinea",
    (-4000, "R"),
)
rule("Achaean League|Samo's Empire|Etruscans", (-4000, "L"))
rule(
    "Mycenaean Greece|Zapotec Civilization|Neo-Hittite states|Greek Colonies|Phoenician Colonies|Norse|Viking settlements|Philistia|Greek Dark Ages",
    (-4000, "U"),
)
rule("Georgia", (-4000, "M"), (1918, "R"), (1921, "P"), (1991, "R"))
rule("Cyprus Condominium", (-4000, "?"))
rule("Kingdom of Bhutan", (1, "M"), (2008, "C"))
rule("Principality of Monaco", (1, "M"), (1911, "C"))
rule("Principality of Andorra", (1, "M"), (1993, "C"))
rule(
    "Pahlavi dynasty|Jamaica|Solomon Islands|Grenada|Saint Kitts|Saint Kitts and Nevis",
    (1, "C"),
)
rule(
    "Ghana",
    (1, "C"),
    (1960, "R"),
    (1966, "A"),
    (1969, "R"),
    (1972, "A"),
    (1979, "R"),
    (1981, "A"),
    (1993, "R"),
)
rule("Malta", (1, "D"), (1964, "C"), (1974, "R"))
rule(
    "Guinea",
    (1958, "R"),
    (1984, "A"),
    (1993, "R"),
    (2008, "A"),
    (2010, "R"),
    (2021, "A"),
)
rule(
    "Republic of the Niger|Niger",
    (1960, "R"),
    (1974, "A"),
    (1989, "R"),
    (1996, "A"),
    (1999, "R"),
    (2010, "A"),
    (2011, "R"),
    (2023, "A"),
)
rule("Gabon", (1960, "R"), (2023, "A"))
rule("Burkina Faso", (1960, "R"), (1980, "A"), (1991, "R"), (2022, "A"))
rule(
    "Republic of Sudan|Sudan",
    (1956, "R"),
    (1958, "A"),
    (1964, "R"),
    (1969, "A"),
    (1986, "R"),
    (1989, "A"),
    (1993, "R"),
    (2021, "A"),
)
rule("Israel", (1917, "D"), (1948, "R"))
rule("Somalia", (1960, "R"))
rule(
    "Kingdom of Thailand|Thailand|Siam|Rattanakosin Kingdom",
    (1, "M"),
    (1932, "C"),
    (2014, "A"),
    (2019, "C"),
)

rule("Italy", (-4000, "U"), (1861, "C"), (1946, "R"))
rule("Ireland", (1922, "C"), (1949, "R"))
rule("Trinidad", (1962, "C"), (1976, "R"))
rule(
    "French Guiana|Puerto Rico|Montserrat|Saint Martin|Saint Barthelemy|American Samoa|Turks and Caicos Islands|Niue",
    (1900, "D"),
)
rule("Tonga", (1875, "C"))
rule("Haiti|Chad|Syria", (1994, "R"))
rule("Fiji", (1970, "C"), (1987, "R"), (2006, "A"), (2014, "R"))
rule(
    "State of Qatar|Qatar|Kingdom of Saudi Arabia|Saudi Arabia|United Arab Emirates",
    (1, "M"),
)


# Chinese successor states, regional kingdoms and ruling houses.
rule(
    "Tuyuhun|Cheng Han|Former Zhao|Former Liang|Former Yan|Later Zhao|Western Qin|Northern Wei|Western Yan|Later Yan|Later Qin|Northern Liang|Southern Yan|Northern Yan|Eastern Wei|Northern Qi|Northern Zhou|Southern Han|Former Shu|Wuyue|Southern Chu|Southern Wu|Former Jin|Jingnan|Later Shu|Southern Tang|Northern Han",
    (1, "M"),
)
rule(
    "Baekje|Tarumanagara|Rugiland|Thuringian states|Dál Riata|Hwicce|Old Great Bulgaria|Carantania|Unified Silla|Balhae|Lotharingia|Lower Burgundy|Upper Burgundy|Hubaekje|Taebong|Kahuripan|Denmark-England|Takrur|Angevins|House of Hohenstaufen|House of Wittelsbach|House of Anjou-Sicily|Nizhny Novgorod|Germiyanids|Injuids|Chobanids|House of Tocco|House of Valois-Anjou|Tondo|Moravian Serbia|Maynila|Lan Na|Nawabs of Bengal|Nawab of Awadh|Afsharid Iran|Electorate of Württemberg|Electorate of Hesse|Electorate of Salzburg|Kashmir and Jammu",
    (1, "M"),
)
rule("Anglo-Saxon England|Duchies of Poland|Khanates of the Caucasus", (1, "U"))
rule(
    "Livonian Brothers of the Sword|Patriarchate of Aquileia|Mahdist State|Taliban",
    (1, "T"),
)
rule("White Horde", (1, "K"))
rule("Kelantan", (1, "S"))
rule("Negeri Sembilan", (1, "E"))
rule("Livonian Conference|Union of Utrecht|Oghuz Turks", (1, "L"))
rule(
    "North West Company|French Louisiana|Ottoman Tripolitania|Omani Slave Coast",
    (1, "D"),
)
rule(
    "Free City of Bremen|Free City of Lübeck|State of Buenos Aires|Los Altos|Bosnia and Herzegovina|Serbia-Montenegro",
    (1, "R"),
)
rule(
    "Sierra Leone",
    (1961, "C"),
    (1967, "A"),
    (1968, "C"),
    (1971, "R"),
    (1992, "A"),
    (1996, "R"),
    (1997, "A"),
    (1998, "R"),
)
rule("Mauritius", (1968, "C"), (1992, "R"))
rule("Khmer Rouge|Communist Party of China|Chinese Communists", (1, "P"))
rule("Spanish Nationalists", (1, "A"))
rule("Bangladesh", (1971, "R"), (1975, "A"), (1991, "R"))
rule("Republic of China", (1912, "R"), (1928, "P"), (1948, "R"))
rule("Singapore", (1965, "R"))
rule("Portuguese Republic", (1910, "R"), (1926, "A"))
rule(
    "French Third Republic|French Second Republic|French First Republic|French Fourth Republic|French Fifth Republic",
    (1, "R"),
)

# Modern reference, using the same 2024 cutoff as the historical series.
CROWNS = set(
    "Andorra|Antigua and Barbuda|Australia|The Bahamas|Bahrain|Belgium|Belize|Bhutan|Cambodia|Canada|Denmark|Grenada|Jamaica|Japan|Jordan|Kuwait|Lesotho|Liechtenstein|Luxembourg|Malaysia|Monaco|Morocco|Netherlands|New Zealand|Norway|Papua New Guinea|Saint Kitts and Nevis|Saint Lucia|Saint Vincent and the Grenadines|Solomon Islands|Spain|Sweden|Thailand|Tonga|Tuvalu|United Kingdom".split(
        "|"
    )
)
ROYAL = set("Brunei|eSwatini|Oman|Qatar|Saudi Arabia|United Arab Emirates".split("|"))
MILITARY = set("Burkina Faso|Gabon|Guinea|Mali|Myanmar|Niger|Sudan".split("|"))
PARTY = set("China|Cuba|Eritrea|Laos|North Korea|Vietnam".split("|"))


def reference(n, item):
    if n in (
        "Western Sahara",
        "Siachen Glacier",
        "Libya",
        "Syria",
        "Yemen",
        "Palestine",
        "Haiti",
    ):
        return "?"
    if n in ("Iran", "Vatican", "Afghanistan"):
        return "T"
    if n in CROWNS:
        return "C"
    if n in ROYAL:
        return "M"
    if n in MILITARY:
        return "A"
    if n in PARTY:
        return "P"
    if item["type"] == "Dependency" or n in (
        "Aland",
        "Falkland Islands",
        "Aruba",
        "Curaçao",
        "Greenland",
        "Sint Maarten",
        "Hong Kong S.A.R.",
        "Macao S.A.R",
        "Jersey",
        "Guernsey",
        "Isle of Man",
        "British Indian Ocean Territory",
    ):
        return "D"
    return "R"


def identify(text):
    if re.search(
        r"\b(colony|protectorate|colonial territory|dependent territory|crown dependency|overseas territory|viceroyalty|mandate territory|trading post|colonial administration)\b",
        text,
    ):
        return "D"
    if re.search(
        r"\b(shogunate|military (dictatorship|government|junta|regime)|stratocracy)\b",
        text,
    ):
        return "A"
    if re.search(
        r"\b(communist state|communist dictatorship|one.party state|single.party state|soviet republic)\b",
        text,
    ):
        return "P"
    if re.search(
        r"\b(constitutional monarchy|parliamentary monarchy|dual monarchy)\b", text
    ):
        return "C"
    if re.search(
        r"\b(theocracy|prince.bishopric|prince.archbishopric|papacy|ecclesiastical principality|imamate)\b",
        text,
    ):
        return "T"
    if re.search(r"\b(confederacy|confederation|league|tribal confederation)\b", text):
        return "L"
    if re.search(
        r"\b(monarchy|kingdom|sultanate|caliphate|duchy|earldom|margraviate|principality|khanate|khaganate|emirate|despotate|dynasty|taifa|countship|county of|rajahnate|tsardom|pharaoh|shahdom|beylik|sultan|hereditary empire|archduchy)\b",
        text,
    ):
        return "M"
    if re.search(
        r"\b(republic|presidential system|free imperial city|imperial free city)\b",
        text,
    ):
        return "R"
    if re.search(r"\b(city.states|chiefdoms|kingdoms|tribes|principalities)\b", text):
        return "U"


def year(value, default):
    match = re.match(r"^(-?[0-9]+)-", value or "")
    return int(match[1]) if match else default


def classify(n, y, q, title="", parent=None):
    if n in (
        "Holy Roman Empire",
        "Polish-Lithuanian Commonwealth",
        "Polish–Lithuanian Commonwealth",
    ):
        return ["E", "profile"]
    if n in ("Mongol Empire", "Golden Horde", "Ilkhanate", "Crimean Khanate"):
        return ["K", "profile"]
    if n in ("Mamluk dynasty", "Mamluk Sultanate", "Delhi Sultanate"):
        return ["S", "profile"]
    if n in ("Giudicato of Arborea", "Giudicato of Logudoro", "Tamna", "Namayan"):
        return ["M", "profile"]

    if (
        parent
        and y >= 1500
        and parent not in (n, "Holy Roman Empire", "German Confederation")
    ):
        return ["D", "affiliation"]
    if n in RULES:
        for date, code in reversed(RULES[n]):
            if y >= date:
                return [code, "profile"]
    institution = n.lower()
    if "caliphate" in institution:
        return ["H", "label"]
    if re.search(r"\b(?:khanate|khaganate)\b", institution):
        return ["K", "label"]
    if re.search(r"\b(?:emirate|sultanate)\b", institution):
        return ["S", "label"]
    candidates = []
    for prop, rank in [("P122", 0), ("P31", 3)]:
        for r in facts[prop].get(q, []):
            if not year(r.get("a"), -9999) <= y <= year(r.get("b"), 9999):
                continue
            if r.get("y") and year(r["y"], 0) != y:
                continue
            label = r["valueLabel"]
            code = identify(label.lower())
            if code:
                score = rank + (0 if r.get("a") or r.get("b") else 1)
                candidates.append(
                    (score, "DAPCTLMRU".index(code), code, q + "|" + label)
                )
    if candidates:
        _, _, code, why = min(candidates)
        return [code, why]
    code = identify((n + " " + title).lower())
    if code:
        return [code, "label"]
    for claim in facts["P31"].get(q, []):
        if claim["valueLabel"].lower() in (
            "ethnic group",
            "indigenous people",
            "historical ethnic group",
            "archaeological culture",
            "people",
            "tribe",
            "indigenous peoples",
            "ethnic community",
        ):
            return ["G", q + "|" + claim["valueLabel"]]
    return ["?", ""]


def main(cache):
    global facts
    summary = read("summaries")
    titles = [r[0] for r in summary["articles"]]
    pages = fetch(titles, cache.parent / "bios/cache.json")
    qids = [pages[t]["pageprops"]["wikibase_item"] for t in titles]
    rows = [
        i
        for block in read("chronology")["blocks"]
        for i in read("maps/period-" + str(block))
        if i["start"] >= block
    ]
    ids = set(qids) | {i["qid"] for i in rows}
    facts = {prop: statements(ids, prop, cache) for prop in ["P122", "P31"]}
    today = read("maps/present")
    present = {n: [reference(n, i), "profile"] for n, i in today.items()}
    history = {}
    for r in sorted(rows, key=lambda r: r["start"]):
        n = r["name"]
        q = r["qid"]
        series = history.setdefault(n, [])
        dates = {r["start"]} | {d for d, _ in RULES.get(n, [])}
        for prop in facts.values():
            for statement in prop.get(q, []):
                dates.update(
                    [
                        year(statement.get("a"), -9999),
                        year(statement.get("b"), 9999) + 1,
                    ]
                )
        for y in sorted(d for d in dates if r["start"] <= d <= r["end"]):
            info = classify(n, y, q, r["wiki"])
            if not series or info != series[-1][1:]:
                series.append([y, *info])
    classic = {}
    for yr in read("atlas")["names"]:
        if yr == "present":
            continue
        y = int(yr)
        data = classic[yr] = {}
        for n, i in read("maps/" + yr).items():
            match = next(
                (idx for end, idx in summary["classic"].get(n, []) if y <= end), None
            )
            q, title = (qids[match], titles[match]) if match is not None else ("", "")
            result = classify(n, y, q, title, i.get("parent"))
            if (
                y >= 1994
                and result[0] == "?"
                and present.get(n, [None])[0] in ("C", "R", "D")
            ):
                result = present[n]
            data[n] = result
    output = json.dumps(
        dict(history=history, classic=classic, present=present),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    (PAGE / "governments.js").write_text(
        "// Wikidata P122 and P31 (CC0), with atlas classifications. See governments.py.\nconst governments = "
        + output
        + ";\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
