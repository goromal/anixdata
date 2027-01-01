// The legend describes the selected snapshot, independent of the palette.
const forms = {
  M: ["Monarchy", "#dc9664"],
  C: ["Constitutional monarchy", "#e5c652"],
  E: ["Elective monarchy", "#c281a4"],
  K: ["Khanate", "#ac97ce"],
  S: ["Sultanate or emirate", "#7fb56e"],
  H: ["Caliphate", "#439581"],
  R: ["Republic", "#72add2"],
  P: ["One-party state", "#ce6660"],
  A: ["Military rule", "#89814f"],
  T: ["Religious rule", "#8a83c5"],
  L: ["League or confederacy", "#62bdbc"],
  D: ["Dependent territory", "#98a9ac"],
  U: ["Multiple polities", "#d0b698"],
  V: ["Rival governments", "#b05f46"],
  G: ["People or culture", "#b4ba93"],
  "?": ["Unclassified", "#d6d6ca"],
};
let byGovernment = false,
  focusForm = "";
const governmentFor = (name) => {
  if (current === "present") return governments.present[name];
  if (alternative) return governments.classic[current][name];
  const entry = governments.history[name]?.findLast(([start]) => start <= current);
  return entry?.slice(1) || ["?", ""];
};
function formColor(name) {
  return forms[governmentFor(name)[0]][1];
}
function matchesForm(name) {
  return !focusForm || governmentFor(name)[0] === focusForm;
}
function updateLegend() {
  const key = $("key");
  $("scheme").setAttribute("aria-pressed", String(byGovernment));
  key.hidden = !byGovernment;
  if (!byGovernment) return;
  const counts = {};
  for (const n in layer) {
    const code = governmentFor(n)[0];
    counts[code] = (counts[code] || 0) + 1;
  }
  const active = key.contains(document.activeElement);
  const scroll = key.scrollLeft;
  key.replaceChildren();
  for (const code of ["", ...Object.keys(forms)]) {
    if (code && !counts[code] && focusForm !== code) continue;
    const b = button(key, "", () => setScheme(true, focusForm === code ? "" : code));
    b.dataset.code = code;
    b.setAttribute("aria-pressed", String(focusForm === code));
    if (code) add(b, "i").style.background = forms[code][1];
    add(b, "span", code ? forms[code][0] : "All");
    add(b, "strong", code ? counts[code] || 0 : Object.keys(layer).length);
    b.title = code ? "Highlight " + forms[code][0].toLowerCase() : "Show all governments";
    if (active && code === focusForm) b.focus({ preventScroll: true });
  }
  key.scrollLeft = scroll;
}
function setScheme(enabled, code = "") {
  byGovernment = enabled;
  focusForm = enabled ? code : "";
  const scroll = $("facts").scrollTop;
  const open = $("facts").querySelector("details[open]");
  updateLegend();
  mapView.load(layer);
  renderPanel(selected, false);
  if (open) $("facts").querySelector("details")?.setAttribute("open", "");
  $("facts").scrollTop = scroll;
  remember();
}
$("scheme").onclick = () => setScheme(!byGovernment);

const sitesPopulation = {
  Uruk: [
    "40,000–50,000",
    "A reconstruction for late Uruk, based on settlement area. The precise date and density are uncertain.",
    "https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/heartland_of_cities.pdf#page=105",
  ],
  Hierakonpolis: [
    "5,000–10,000",
    "An estimate for the earlier Predynastic settlement, during Naqada IC–IIA. The population in 3200 BCE is uncertain.",
    "https://www.cambridge.org/core/books/archaeology-of-urbanism-in-ancient-egypt/origins-of-urban-society/7827A646AACBAEEEFCC7CF442E904D2B",
  ],
  Susa: [
    "Unknown",
    "Early excavations left too little evidence to give a reliable city population for this date.",
    "https://pzacad.pitzer.edu/~lyamane/ianmorris.pdf#page=117",
  ],
  "Caral-Supe": [
    "About 3,000",
    "Estimated peak population of the city of Caral. The entire Supe Valley supported other settlements.",
    "https://www.zonacaral.gob.pe/downloads/publicaciones/the-social-and-cultural-values-of-caral-supe-2008-ingles.pdf#page=45",
  ],
  "Great Zimbabwe": [
    "Disputed",
    "Older peak estimates reached 20,000. Archaeological reassessments suggest far fewer simultaneous residents. No secure figure survives for 1250.",
    "https://pubmed.ncbi.nlm.nih.gov/28614397/",
  ],
};
// Nearby observations for islands missing from the 1938 grid. Keep their
// dates and scope visible rather than treating these as grid-cell totals.
const islands1938 = {
  "Gilbert and Ellice Islands": [
    "33–34k",
    "The 1931 census counted 33,699 inhabitants across the colony. This includes outlying islands.",
    "https://hbs.bpbmwebdata.org/pubs-online/pdf/sp23.pdf#page=18",
    "Census · 1931",
  ],
  "Rapa Nui": [
    "450–460",
    "The 1935 maritime census counted 454 inhabitants of Easter Island.",
    "https://www.memoriachilena.gob.cl/archivos2/pdfs/MC0062395.pdf#page=137",
    "Census · 1935",
  ],
  Saipan: [
    "At least 25,000",
    "A historical report estimated 25,000 Japanese residents in 1938. This partial figure excludes other residents, so a total cannot be inferred.",
    "https://www.history.navy.mil/research/histories/naval-aviation-history/naval-aviation-news/back-issues/1940/1944/may-15.html#page=25",
    "Partial estimate",
  ],
};
const unSource = "https://ourworldindata.org/grapher/population-with-un-projections";
const hydeSource = "https://doi.org/10.24416/UU01-94FNH0";
// HYDE 3.2 section 5, range A. Use as a sensitivity scenario for the
// mapped portion. Local errors and changes in boundaries can be larger.
const margins = [
  [-10000, 0.95],
  [1, 0.75],
  [850, 0.5],
  [1700, 0.25],
  [1800, 0.1],
  [1900, 0.05],
  [2000, 0.01],
];
function margin(year) {
  const i = margins.findIndex(([y]) => y >= year);
  if (i < 0) return 0.01;
  if (i === 0) return margins[0][1];
  const [a, lo] = margins[i - 1],
    [b, hi] = margins[i];
  return lo + ((year - a) / (b - a)) * (hi - lo);
}
function bounds(value, fraction) {
  if (!value || value < 1) return "Unknown";
  const step = Math.max(1, 10 ** (Math.floor(Math.log10(value)) - 1));
  const low = Math.floor((value * (1 - fraction)) / step) * step;
  const high = Math.max(low + step, Math.ceil((value * (1 + fraction)) / step) * step);
  const scale = low >= 1e9 ? 1e9 : low >= 1e6 ? 1e6 : low >= 10000 ? 1000 : 1;
  const suffix = { 1: "", 1000: "k", 1000000: "M", 1000000000: "B" }[scale];
  const number = (n) => (n / scale).toLocaleString("en-US", { maximumFractionDigits: 3 });
  return number(low) + "–" + number(high) + suffix;
}
function gridEstimate(name, item) {
  const y = Math.min(current, populations.years.at(-1));
  if (alternative) return [populations.classic[current][name], format(current)];
  const [first, ...values] = populations.history[name]?.[item.start]?.grid || [];
  const offset = populations.years.indexOf(first);
  const i = populations.years.findLastIndex((t) => t <= y);
  const a = populations.years[i],
    b = populations.years[i + 1];
  const base = values[i - offset];
  const value = y === a ? base : base + ((values[i - offset + 1] - base) * (y - a)) / (b - a);
  const stamp = (t) => (t === 0 ? "the turn of the era" : format(t));
  return [value, y === a ? stamp(a) : stamp(a) + " and " + stamp(b)];
}
function populationFor(name, item, links = []) {
  if (current !== "present" && !alternative && !item.qid && sitesPopulation[name])
    return [...sitesPopulation[name], "Site estimate"];
  if (alternative && current === 1938 && islands1938[name]) return islands1938[name];
  if (name === "Achaemenid Empire" && current >= -510 && current <= -490)
    return [
      "17–35M",
      "Published estimates of the empire’s population around 500 BCE vary from 17 million to 30–35 million.",
      "https://achaemenica.org/articles/the-population-of-the-empire",
      "Historical range",
    ];
  const modern = current === "present";
  const data = modern
    ? null
    : alternative
      ? populations.classic[current][name]
      : populations.history[name]?.[item.start];
  if (modern || (data?.un && current >= 1950)) {
    const [count, y] = modern
      ? populations.present[name]
      : [data.un[alternative ? 0 : current - Math.max(1950, item.start)], current];
    const earth = modern && y !== 2026;
    const kind = earth ? "Natural Earth" : y > 2023 ? "UN projection" : "UN estimate";
    return [
      count ? bounds(count, 0) : "No residents",
      kind +
        " for " +
        y +
        " · " +
        count.toLocaleString("en-US") +
        " people. The displayed band rounds a single figure to show its approximate scale.",
      earth ? "https://www.naturalearthdata.com/downloads/50m-cultural-vectors/" : unSource,
      kind + " · " + y,
    ];
  }
  const y = Math.min(current, populations.years.at(-1));
  const [value, dates] = gridEstimate(name, item);
  // Political groupings can contain detached holdings. Keep the figure for
  // the main outline in the notes and say exactly what the sum includes.
  if (links.length && current < 1950) {
    const linked = links.map((n) => gridEstimate(n, layer[n])[0]);
    const total = linked.reduce((sum, next) => sum + next, value);
    if (total > 0) {
      const missing = linked.filter((x) => !x).length;
      const main =
        value >= 1
          ? " The selected portion alone accounts for roughly " + bounds(value, margin(y)) + "."
          : "";
      return [
        bounds(total, margin(y)),
        "Sum of the mapped portions, including " +
          links.length +
          " linked territories. Omitted areas or overlaps can affect this approximation." +
          main +
          (missing ? " Grid values are missing for " + missing + " linked territories." : "") +
          " Based on HYDE grids for " +
          dates +
          ".",
        hydeSource,
        "Mapped group · rough",
      ];
    }
  }
  if (!value || value < 1)
    return [
      "Unknown",
      "The population grid does not resolve this territory reliably. Empty cells can include inhabited islands or small settlements.",
      hydeSource,
      "Insufficient data",
    ];
  const width = margin(y);
  const note = alternative
    ? "HYDE grid estimate for this map."
    : "Based on HYDE population grids for " + dates + ".";
  return [
    bounds(value, width),
    note +
      " The atlas applies a ±" +
      (width * 100).toFixed(1) +
      "% scenario to residents inside the outline and rounds outward. Local uncertainty can be larger.",
    hydeSource,
    y < 1700 ? "Very approximate" : "Modeled range",
  ];
}
function showSociety(facts, name, item, links) {
  const [code, why] = governmentFor(name);
  const [value, note, url, quality] = populationFor(name, item, links);
  const group = add(facts, "div");
  group.id = "society";
  const pop = add(group, "div");
  add(pop, "span", links.length && current >= 1950 ? "Population · portion" : "Population");
  add(pop, "strong", value).id = "population";
  add(pop, "span", quality);
  const system = add(group, "div");
  add(system, "span", current === "present" ? "Government · 2024" : "Government");
  const label = add(system, "strong");
  label.id = "government";
  if (byGovernment) add(label, "i").style.background = forms[code][1];
  label.append(forms[code][0]);
  const more = button(system, "About these figures", () => {
    info.hidden = !info.hidden;
    more.setAttribute("aria-expanded", String(!info.hidden));
    more.textContent = info.hidden ? "About these figures" : "Hide notes";
  });
  more.setAttribute("aria-expanded", "false");
  more.setAttribute("aria-controls", "method");
  const info = add(facts, "small", note + " ");
  info.id = "method";
  info.hidden = true;
  link(info, "Population source", url);
  if (links.length && !quality.startsWith("Mapped group"))
    info.append("Population covers the selected territory alone. Linked regions are excluded. ");
  if (code === "G")
    info.append(
      "The map names a people or culture. It may encompass several systems of government. ",
    );
  if (code === "?") info.append("No single government could be established at this date.");
  else if (why === "affiliation")
    info.append("The comparison map records this territory under another power.");
  else if (why === "label")
    info.append("Government inferred from the historical title or source label.");
  else if (why.includes("|")) {
    const [qid, claim] = why.split("|");
    info.append("Classified from “" + claim + "” in ");
    link(info, "Wikidata", "https://www.wikidata.org/wiki/" + qid);
  } else
    info.append(
      "The atlas groups forms of rule into broad categories. Transitions are shown by year.",
    );
}
