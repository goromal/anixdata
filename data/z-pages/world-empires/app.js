// Period scripts and the alternative maps are local, lazily loaded assets.
const maps = {},
  periods = {},
  loads = new Map();
// A constitution or succession can change without a new outline.
const transitions = Object.values(governments.history).flatMap((series) =>
  series.filter((entry, i) => i && entry[1] !== series[i - 1][1]).map(([year]) => year),
);
const years = [...new Set([...chronology.years, ...transitions])].sort((a, b) => a - b);
years.push("present");
$("edition").textContent = readings.edition;
const slider = $("slider"),
  query = $("query"),
  results = $("results");
const spans = chronology.spans,
  classicDates = new Map(),
  markers = new Map();
const siteNames = { "Song dynasty": "Southern Song", "Delhi Sultanate": "Mamluk dynasty" };
for (const [year, points] of Object.entries(chronology.sites)) {
  for (const n of Object.keys(points)) {
    if (!spans[siteNames[n] || n]) markers.set(n, Number(year));
  }
}
for (const year of years) {
  for (const n of atlas.names[year] || []) {
    if (!classicDates.has(n)) classicDates.set(n, []);
    classicDates.get(n).push(year);
  }
}
const allNames = new Set([...Object.keys(spans), ...markers.keys(), ...classicDates.keys()]);
let current,
  selected,
  timer,
  lifetime,
  request = 0,
  browsing = false,
  alternative = false,
  layer = {};
const format = (year) =>
  year === "present" ? "Present" : Math.abs(year) + (year < 0 ? " BCE" : " CE");
function range(start, end) {
  if (start === end) return format(start);
  return (start < 0 && end > 0 ? format(start) : Math.abs(start)) + " – " + format(end);
}
function normalize(s) {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/[’']/g, "")
    .replace(/[-_]/g, " ");
}
function add(parent, tag, text = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}
function button(parent, text, action) {
  const b = add(parent, "button", text);
  b.onclick = action;
  return b;
}
function link(parent, title, url) {
  const a = add(parent, "a", title + " ↗");
  a.href = url;
  a.target = "_blank";
  a.rel = "noopener";
}
function loadScript(key, src) {
  if (!loads.has(key)) {
    loads.set(
      key,
      new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "maps/" + src + ".js";
        script.onload = resolve;
        script.onerror = () => {
          loads.delete(key);
          reject(new Error(src));
        };
        document.head.append(script);
      }),
    );
  }
  return loads.get(key);
}
async function loadMap(year, classic) {
  if (classic || year === "present") {
    await loadScript(year, year);
    return maps[year];
  }
  const start = chronology.blocks.findLast((y) => y <= year);
  const key = "period-" + start;
  await loadScript(key, key);
  const entries = periods[start].filter((r) => r.start <= year && year <= r.end);
  const data = Object.fromEntries(entries.map((item) => [item.name, item]));
  for (const [n, point] of Object.entries(chronology.sites[year] || {})) {
    const name = siteNames[n] || n;
    // Site coordinates are annotations. Keep the polygon's label and bounds.
    data[name] = {
      ...data[name],
      site: sites[year][n],
      marker: point,
      point: data[name]?.point || point,
    };
  }
  return data;
}

function remember() {
  if (!current) return;
  const hash = new URLSearchParams({ year: current });
  if (selected) hash.set("entity", selected);
  if (byGovernment) hash.set("colors", "government");
  if (focusForm) hash.set("focus", focusForm);
  if (alternative) hash.set("map", "classic");
  if (lifetime) hash.set("scope", "life");
  history.replaceState(null, "", "#" + hash);
}
function selectEntity(name, locate = false) {
  pause();
  request++;
  if (lifetime && lifetime.name !== name) setTimeline(null);
  renderPanel(name, locate);
  remember();
}

function readingFor(item) {
  const keys = readings.index[item.name]?.[item.wiki] || [];
  return keys.find((slug) => {
    const r = readings.entries[slug];
    return r.start <= current && current <= r.end;
  });
}
function addReading(facts, item) {
  const slug = readingFor(item);
  if (!slug) return;
  const r = readings.entries[slug];
  const atYear = (rows) => [
    ...new Set(rows.filter(([a, b]) => a <= current && current <= b).map((r) => r[2])),
  ];
  const cities = atYear(r.capitals),
    rulers = atYear(r.rulers);
  if (!cities.length && !rulers.length && !r.aliases.length) return;
  const section = add(facts, "details");
  add(section, "summary", "More context · " + format(current));
  add(
    section,
    "small",
    "AI-compiled notes from World Empires. Dates and identifications may be uncertain.",
  );
  const list = add(section, "dl");
  for (const [label, values] of [
    ["Capital or court", cities],
    ["Rulers recorded for this year", rulers],
    ["Other names", r.aliases],
  ]) {
    if (!values.length) continue;
    add(list, "dt", label);
    add(list, "dd", values.join(" · "));
  }
  link(section, r.name + " at World Empires", "https://worldempires.co.uk/empire/" + slug);
}
function home(network, year) {
  return network.home === "United Kingdom" && year === 1783 ? "Great Britain" : network.home;
}
function appearancePicker(row, name, item, network) {
  const choices = [];
  if (!network)
    for (const [start, end] of spans[name] || []) {
      choices.push({
        year: start,
        classic: false,
        label: range(start, end),
        active: item.start === start,
      });
    }
  for (const year of network?.years || classicDates.get(name) || []) {
    const classic = year !== "present";
    choices.push({
      year,
      classic,
      label: format(year) + (classic ? " · Alternative" : ""),
      active: current === year && alternative === classic,
    });
  }
  if (choices.length < 2) return;
  const ranges = spans[name] || [];
  if (item.qid && ranges.length >= 3 && !chronology.totals[name]) {
    const chart = row("Mapped area by snapshot", " ");
    const bars = add(chart, "div");
    bars.className = "bars";
    const peak = Math.max(...ranges.map((r) => r[2]));
    const caption = add(
      chart,
      "small",
      format(ranges[0][0]) + " to " + format(ranges.at(-1)[1]) + " · variable steps",
    );
    const defaultCaption = caption.textContent;
    bars.onpointerleave = () => (caption.textContent = defaultCaption);
    for (const [a, b, area] of ranges) {
      const bar = button(bars, "", () => {
        pause();
        show(a, name, true);
      });
      // Keyboard users have the equivalent date selector immediately below.
      bar.tabIndex = -1;
      bar.title = range(a, b) + " · " + area.toLocaleString("en-US") + " km²";
      bar.setAttribute("aria-label", bar.title);
      bar.onpointerenter = () => (caption.textContent = bar.title);
      bar.style.setProperty("--height", Math.max(5, (100 * area) / peak) + "%");
      if (a === item.start) bar.setAttribute("aria-current", "date");
    }
  }
  const control = row("Explore this entry", " ");
  control.className = "years";
  const prev = button(control, "‹", () => jump(select.selectedIndex - 1));
  const select = add(control, "select");
  const next = button(control, "›", () => jump(select.selectedIndex + 1));
  select.setAttribute("aria-label", "Map dates for " + name);
  prev.setAttribute("aria-label", "Previous map for " + name);
  next.setAttribute("aria-label", "Next map for " + name);
  choices.sort(
    (a, b) =>
      (a.year === "present" ? Infinity : a.year) - (b.year === "present" ? Infinity : b.year),
  );
  for (const c of choices) select.add(new Option(c.label, c.year, false, c.active));
  prev.disabled = select.selectedIndex === 0;
  next.disabled = select.selectedIndex === choices.length - 1;
  function jump(i) {
    const c = choices[i];
    pause();
    show(c.year, network ? home(network, c.year) : name, true, c.classic);
  }
  select.onchange = () => jump(select.selectedIndex);
}
function articleFor(name, item, network) {
  let index;
  if (network) index = summaries.networks[network.title];
  else if (current === "present") index = summaries.present[name];
  else if (item.qid) index = summaries.history[name + "|" + item.wiki];
  else index = summaries.classic[name]?.find(([end]) => current <= end)?.[1];
  return summaries.articles[index];
}
function setExpanded(expanded) {
  $("detail").classList.toggle("expanded", expanded);
  $("expand").setAttribute("aria-expanded", String(expanded));
  $("expand").textContent = expanded ? "Shrink" : "Expand";
}
function renderPanel(name, locate) {
  selected = name;
  const facts = $("facts");
  $("detail").hidden = !name;
  if (!name) {
    setExpanded(false);
    mapView.highlight(null, []);
    return;
  }
  const item = layer[name];
  const network =
    alternative && networks.find((n) => n.years.includes(current) && home(n, current) === name);
  const links = Object.keys(layer).filter(
    (n) =>
      n !== name &&
      (network
        ? network.parents.includes(layer[n].parent) || network.extra.includes(n)
        : layer[n].groups?.includes(name)),
  );
  mapView.highlight(name, links);
  const profileName =
    {
      "Northern Song": "Song dynasty",
      "Southern Song": "Song dynasty",
      "Mamluk dynasty": "Delhi Sultanate",
    }[name] || name;
  const [period, centers, description, source, kind] = network
    ? [name + " · " + format(current), null, network.note, network.source, "Imperial network"]
    : profiles[profileName] || [];
  const restoreFocus = document.activeElement.id === "lifespan";
  facts.replaceChildren();
  const eyebrow = add(
    facts,
    "div",
    (item.reconstruction && "Reconstructed outline") ||
      kind ||
      item.type ||
      (item.site && !item.path ? "Selected site" : item.qid ? "Historical territory" : "Map entry"),
  );
  eyebrow.className = "eyebrow";
  const swatch = document.createElement("i");
  swatch.style.background = mapView.color(name);
  eyebrow.prepend(swatch);
  add(facts, "h2", network?.title || name);
  add(facts, "b", period || format(current));
  const run = !network && (lifetime || lifespanFor(name, current));
  if (run) {
    const control = button(facts, "", () => {
      if (lifetime) togglePlayback();
      else startLifetime(run);
    });
    control.id = "lifespan";
    add(control, "strong");
    add(control, "span", range(run.first, run.last));
    control.title = "Follow " + run.name + " on the primary map";
    updatePlayback();
    if (restoreFocus) control.focus({ preventScroll: true });
  }
  showSociety(facts, name, item, links);
  if (item.reconstruction) {
    const [context, url] = item.reconstruction;
    const note = add(facts, "small", context + " ");
    link(note, "Library of Congress", url);
    add(
      facts,
      "small",
      "The national outline matches both maps surrounding this gap in Cliopatria. Control varied within these borders.",
    );
  }
  const article = articleFor(name, item, network);
  const [title, revision, ...paragraphs] = article || [];
  for (const text of article ? paragraphs : description?.split("\n\n") || []) add(facts, "p", text);
  if (article) {
    const credit = add(facts, "small", "Adapted from ");
    credit.className = "credit";
    credit.title = title + " · English Wikipedia contributors";
    link(credit, "Wikipedia", "https://en.wikipedia.org/w/index.php?oldid=" + revision);
    link(credit, "CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/");
    if (network) add(facts, "small", network.note);
    if (name === "Assyrian heartland") add(facts, "small", "Only the core region is shaded.");
    if (name === "New Kingdom of Egypt")
      add(facts, "small", "The map emphasizes the Nile heartland.");
  }
  if (name === "Mongol Empire" && current >= 1260)
    add(
      facts,
      "small",
      "This reconstruction groups successor khanates. Compare the separate realms on the 1279 or 1300 alternative map.",
    );
  const list = add(facts, "dl");
  function row(title, value) {
    if (!value) return;
    add(list, "dt", title);
    return add(list, "dd", value);
  }
  if (item.qid) {
    row("Mapped outline", range(item.start, item.end));
    const total = chronology.totals[name]?.find(([a, b]) => a <= current && current <= b)?.[2];
    if (total && links.length) {
      row("Approximate area of group", total.toLocaleString("en-US") + " km²");
      row("Selected portion alone", item.area.toLocaleString("en-US") + " km²");
    } else if (item.area > 0)
      row(
        links.length ? "Area excluding linked territories" : "Approximate mapped area",
        item.area.toLocaleString("en-US") + " km²",
      );
  }
  row("Key places", centers);
  if (item.site !== centers) row("Map marker", item.site);
  if (name === "Roman Empire" && current === 100 && alternative)
    row("Map note", "Includes Trajan’s brief expansion into Mesopotamia in 116 CE.");
  if (name === "Mongol Empire" && current >= 1249 && current <= 1250)
    link(
      row(
        "Regency",
        "Oghul Qaimish served as regent after Güyük’s death in 1248. Möngke became great khan in 1251. ",
      ),
      "Royal Armouries",
      "https://royalarmouries.org/objects-and-stories/stories/the-mongols/the-family-of-genghis-khan",
    );
  if (current === "present") {
    if (item.formal !== name) row("Formal name", item.formal);
    row("Region", item.region);
    row("Capital cities", item.capital);
    if (item.sovereign !== name && item.sovereign !== item.formal)
      row("Sovereign state", item.sovereign);
  } else {
    row("Source label", item.original);
    row("Recorded affiliation", item.parent);
    row(links.length ? "Selected portion overlaps" : "Present-day overlap", item.today?.join(", "));
    if (!description && !item.qid) row("Map location", coordinates(item.point));
  }
  appearancePicker(row, name, item, network);
  if (item.qid) {
    const refs = row("References", " ");
    link(refs, "Wikidata", "https://www.wikidata.org/wiki/" + item.qid);
    for (const id of item.seshat?.split(";") || [])
      link(refs, "Seshat", "https://seshat-db.com/core/polity/" + encodeURIComponent(id) + "/");
    if (source) link(refs, "Wikipedia", wikiUrl(title ? { wiki: title } : item));
    addReading(facts, item);
  }
  const relationships = add(facts, "dl");
  const connect = (label, targets) => {
    add(relationships, "dt", label);
    const group = add(relationships, "dd");
    for (const n of targets) button(group, n, () => selectEntity(n, true));
  };
  if (links.length) connect("Linked territories", links);
  for (const group of item.groups || []) {
    if (group === name) continue;
    if (layer[group]) connect("Part of", [group]);
    else {
      const peers = Object.keys(layer).filter(
        (n) => n !== name && layer[n].groups?.includes(group),
      );
      if (peers.length) connect("Also grouped under " + group, peers);
      else {
        add(relationships, "dt", "Source grouping");
        add(relationships, "dd", group);
      }
    }
  }
  if (alternative && !network)
    for (const n of networks) {
      if (
        n.years.includes(current) &&
        (n.parents.includes(item.parent) || n.extra.includes(name))
      ) {
        add(relationships, "dt", "Explore the empire");
        button(add(relationships, "dd"), n.title, () => selectEntity(home(n, current), true));
      }
    }
  if (!relationships.children.length) relationships.remove();
  const ref = $("reference");
  ref.href =
    source ||
    wikiUrl(title ? { wiki: title } : item) ||
    "https://en.wikipedia.org/w/index.php?search=" +
      encodeURIComponent(name + (current === "present" ? "" : " history"));
  ref.textContent = source
    ? "Read more ↗"
    : title || item.wiki
      ? "Wikipedia ↗"
      : "Wikipedia search ↗";
  facts.scrollTop = 0;
  if (locate) mapView.locate();
}
function wikiUrl(item) {
  if (!item.wiki) return null;
  if (item.wiki.startsWith("id.wikipedia.org/wiki/")) return "https://" + item.wiki;
  return "https://en.wikipedia.org/wiki/" + encodeURIComponent(item.wiki.replaceAll(" ", "_"));
}
function coordinates([x, y]) {
  return (
    (Math.abs(y) / 12).toFixed(1) +
    "° " +
    (y < 0 ? "N" : "S") +
    ", " +
    Math.abs(x) / 10 +
    "° " +
    (x < 0 ? "W" : "E")
  );
}
$("close").onclick = () => selectEntity(null);
$("expand").onclick = () => setExpanded(!$("detail").classList.contains("expanded"));
$("focus").onclick = () => {
  setExpanded(false);
  mapView.locate();
};
$("sources").onclick = () => {
  pause();
  $("notes").showModal();
};

// Use only the run containing this appearance. The next year after 1 BCE is 1 CE.
function lifespanFor(name, year) {
  if (year === "present") {
    name = chronology.present[name];
    year = 2024;
  }
  const ranges = spans[name];
  if (!Array.isArray(ranges)) return null;
  const i = ranges.findIndex(([a, b]) => a <= year && year <= b);
  if (i < 0) return null;
  let [first, last] = ranges[i];
  const nextYear = (y) => (y === -1 ? 1 : y + 1);
  for (let j = i - 1; j >= 0 && nextYear(ranges[j][1]) === first; j--) first = ranges[j][0];
  for (let j = i + 1; j < ranges.length && ranges[j][0] === nextYear(last); j++)
    last = ranges[j][1];
  return first === last ? null : { name, first, last };
}
function timeline() {
  return lifetime?.steps || years;
}
function setTimeline(run) {
  lifetime = run;
  if (run) {
    // Include exact endpoints even if no world snapshot starts in the last year.
    run.steps = [run.first, ...years.filter((y) => run.first < y && y < run.last), run.last];
    $("lifeName").textContent = run.name;
    $("lifeDates").replaceChildren();
    button($("lifeDates"), format(run.first), () => change(0));
    button($("lifeDates"), format(run.last), () => change(run.steps.length - 1));
  }
  $("eras").hidden = $("dates").hidden = !!run;
  $("lifeHeader").hidden = $("lifeDates").hidden = !run;
  const steps = timeline();
  slider.max = steps.length - 1;
  slider.setAttribute("aria-label", run ? "Lifespan of " + run.name : "Map snapshot");
  $("ticks").replaceChildren();
  const stride = run ? Math.max(1, Math.ceil(steps.length / 40)) : 10;
  for (let i = 0; i < steps.length; i += stride)
    add($("ticks"), "i").style.left = (100 * i) / (steps.length - 1) + "%";
  if (current !== undefined) updateTransport();
}
function updateTransport() {
  const steps = timeline();
  // Years entered directly can fall between two recorded changes.
  const i = current === "present" ? steps.length - 1 : steps.findLastIndex((y) => y <= current);
  slider.value = i;
  slider.setAttribute("aria-valuetext", format(current));
  $("prev").disabled = current === steps[0];
  $("next").disabled = current === steps.at(-1);
  if (!lifetime)
    for (const era of $("eras").children)
      era.classList.toggle("active", i >= +era.dataset.start && i < +era.dataset.end);
  updatePlayback();
}
async function show(year, name = selected, locate = false, classic = false, scope = lifetime) {
  const id = ++request;
  const keepPanel = name && selected === name && classic === alternative;
  const scroll = keepPanel ? $("facts").scrollTop : 0;
  const keepReading = keepPanel && $("facts").querySelector("details[open]");
  const compare = year !== "present" && !!atlas.names[year];
  classic = classic && compare;
  results.hidden = true;
  $("error").hidden = true;
  let data;
  try {
    data = await loadMap(year, classic);
  } catch (e) {
    if (id === request) {
      pause();
      $("error").hidden = false;
      console.error(e);
    }
    return;
  }
  if (id !== request) return;
  const first = current === undefined,
    changed = current !== year;
  current = year;
  layer = data;
  alternative = classic;
  if (
    scope &&
    (classic || name !== scope.name || !layer[name] || !(year >= scope.first && year <= scope.last))
  ) {
    pause();
    scope = null;
  }
  if (scope !== lifetime) setTimeline(scope);
  else updateTransport();
  $("date").textContent = format(year);
  $("browse").textContent = "Browse " + Object.keys(layer).length + " entries";
  $("accuracy").textContent =
    year === "present"
      ? "Natural Earth · 5.1.2"
      : classic
        ? "Historical Basemaps"
        : "Cliopatria · approx.";
  $("compare").hidden = !compare;
  $("compare").textContent = classic ? "Back to Cliopatria" : "Compare maps";
  updateLegend();
  mapView.load(layer);
  renderPanel(Object.hasOwn(layer, name) ? name : null, locate);
  if (keepPanel && selected) {
    if (keepReading) $("facts").querySelector("details")?.setAttribute("open", "");
    $("facts").scrollTop = scroll;
  }
  if (!locate && changed && (!first || year !== 100)) mapView.onDate(year);
  remember();
  if (timer) {
    if (current !== timeline().at(-1)) play();
    else pause();
  }
  return true;
}
function change(index) {
  pause();
  const steps = timeline();
  show(steps[Math.max(0, Math.min(index, steps.length - 1))]);
}
function updatePlayback() {
  const replay = lifetime && current === lifetime.last;
  const action = timer ? "Pause" : replay ? "Replay" : "Play";
  $("play").textContent = timer ? "Ⅱ" : "▶";
  $("play").setAttribute(
    "aria-label",
    action + (lifetime ? " lifespan of " + lifetime.name : " timeline"),
  );
  if ($("lifespan")) {
    const label = lifetime ? action : "Play";
    $("lifespan").firstChild.textContent = (lifetime && timer ? "Ⅱ " : "▶ ") + label + " lifespan";
  }
}
function pause() {
  if (timer) request++; // Ignore a playback frame still loading when paused.
  clearTimeout(timer);
  timer = null;
  updatePlayback();
}
function play() {
  clearTimeout(timer);
  timer = setTimeout(() => {
    const steps = timeline();
    show(steps[(+slider.value + 1) % steps.length]);
  }, 1250);
  updatePlayback();
}
async function startLifetime(run) {
  pause();
  setExpanded(false);
  if ((await show(run.first, run.name, true, false, run)) && lifetime === run) play();
}
function togglePlayback() {
  if (timer) pause();
  else if (lifetime && current === lifetime.last) startLifetime(lifetime);
  else play();
}
$("worldTimeline").onclick = () => {
  pause();
  request++;
  setTimeline(null);
  remember();
  $("play").focus();
};
$("compare").onclick = () => {
  pause();
  show(current, selected, false, !alternative);
};
$("play").onclick = togglePlayback;
$("prev").onclick = () => change(+slider.value - (current === timeline()[+slider.value] ? 1 : 0));
$("next").onclick = () => change(+slider.value + 1);
setTimeline(null);
slider.oninput = () => change(+slider.value);
const eras = [
  ["Ancient", -3400],
  ["Classical", -500],
  ["Medieval", 600],
  ["Early modern", 1500],
  ["Modern", 1815],
];
eras.forEach(([title, start], i) => {
  const left = years.indexOf(start),
    right = eras[i + 1] ? years.indexOf(eras[i + 1][1]) : years.length;
  const era = button($("eras"), title, () => {
    mapView.reset();
    change(left);
  });
  era.style.flex = right - left;
  era.dataset.start = left;
  era.dataset.end = right;
});
years.forEach((year, i) => {
  const left = (100 * i) / (years.length - 1) + "%";
  if ([-3400, -300, 100, 400, 800, 1250, 1700, 1815, "present"].includes(year))
    button($("dates"), format(year), () => {
      mapView.reset();
      change(i);
    }).style.left = left;
});
const jump = $("jump"),
  yearInput = $("year"),
  eraInput = $("era");
function pickYear(y, classic = false) {
  jump.close();
  pause();
  mapView.reset();
  show(y, null, false, classic);
}
$("date").onclick = () => {
  pause();
  yearInput.value = current === "present" ? 2024 : Math.abs(current);
  eraInput.value = current < 0 ? "BCE" : "CE";
  eraInput.onchange();
  $("otherDates").value = "";
  jump.showModal();
  yearInput.select();
};
eraInput.onchange = () => (yearInput.max = eraInput.value === "BCE" ? 3400 : 2024);
$("go").onsubmit = (e) => {
  e.preventDefault();
  pickYear(yearInput.valueAsNumber * (eraInput.value === "BCE" ? -1 : 1));
};
for (const y of [-3200, -2300, -500, -323, 100, 720, 1250, 1500, 1700, 1914, 1945, 2024, "present"])
  button($("milestones"), format(y), () => pickYear(y));
for (const y of years)
  if (atlas.names[y] && y !== "present") $("otherDates").add(new Option(format(y), y));
$("otherDates").onchange = (e) => {
  if (e.target.value) pickYear(Number(e.target.value), true);
};
const aliases = {
  "Wari Empire": "Huari",
  "Assyrian heartland": "Neo Assyrian Empire",
  "Alexander’s empire": "Macedonian Empire Alexander the Great",
  Sumer: "Mesopotamia Ur Sumerian",
  "Achaemenid Empire": "Persian empire",
  "Byzantine Empire": "Eastern Roman Empire",
  "United Kingdom": "Britain",
  "British Raj": "India",
  "Great Britain": "Britain",
  "Soviet Union": "USSR",
  "United States": "USA America",
  "Yuan dynasty": "Mongol Empire",
  "Golden Horde": "Mongol Empire",
  Ilkhanate: "Mongol Empire",
  "Chagatai Khanate": "Mongol Empire",
  Aksum: "Axum",
  Uruk: "Mesopotamia Sumer",
};
Object.assign(aliases, {
  "Mamluk dynasty": "Delhi Sultanate",
  "Southern Song": "Song dynasty",
  "Northern Song": "Song dynasty",
  "Macedonian Empire": "Alexander the Great",
  "Mongol Empire": "Genghis Khan Chinggis",
  "Akkadian Empire": "Sargon of Akkad",
});
const terms = new Map();
for (const n of allNames) {
  const ids = Object.values(readings.index[n] || {}).flat();
  const names = ids.flatMap((id) => readings.entries[id].aliases);
  terms.set(n, normalize([n, aliases[n], ...names].join(" ")));
}
const featured = {
  "Macedonian Empire": -323,
  "Mongol Empire": 1250,
  "Roman Empire": 100,
  "Umayyad Caliphate": 720,
  Sumer: -3200,
  "Mughal Empire": 1700,
  "British Empire": 1914,
};
function target(n) {
  if (Object.hasOwn(layer, n)) return [current, alternative];
  const other = classicDates.get(n) || [];
  if (other.includes("present")) return ["present", false];
  if (other.includes(current)) return [current, true];
  if (alternative && spans[n]?.some(([a, b]) => a <= current && current <= b))
    return [current, false];
  if (spans[n]) return [featured[n] || spans[n][0][0], false];
  if (markers.has(n)) return [markers.get(n), false];
  return [other[0], true];
}
function search() {
  if (!current) return;
  const q = normalize(query.value.trim());
  const words = q.split(/\s+/);
  const matches = Array.from(browsing ? Object.keys(layer) : allNames).filter((n) =>
    words.every((word) => terms.get(n)?.includes(word)),
  );
  function rank(n) {
    const text = normalize(n);
    return (
      Number(text === q) * 16 +
      Number(text.startsWith(q)) * 8 +
      Number(!!spans[n]) * 4 +
      Number(!!profiles[n]) * 2 +
      Number(Object.hasOwn(layer, n))
    );
  }
  matches.sort((a, b) => (browsing ? 0 : rank(b) - rank(a)) || a.localeCompare(b));
  results.replaceChildren();
  const heading = add(
    results,
    "strong",
    (browsing ? format(current) : "All eras") + " · " + matches.length + " entries",
  );
  function choice(n, sub, year, name, classic) {
    const b = button(results, n, () => {
      query.value = "";
      query.blur();
      pause();
      show(year, name, true, classic);
    });
    add(b, "span", sub);
  }
  if (!browsing)
    for (const network of networks) {
      if (q.length < 3 || !normalize(network.title).includes(q) || spans[network.title]) continue;
      const year = network.years.includes(current) ? current : network.years.at(-2);
      choice(network.title, "Imperial network · " + format(year), year, home(network, year), true);
      heading.textContent = "All eras";
    }
  if (results.children.length === 1 && !matches.length) heading.textContent = "No matches";
  let offset = 0;
  function more() {
    for (const n of matches.slice(offset, offset + 100)) {
      const [year, classic] = target(n);
      const info = profiles[n]?.[0] || format(year) + (classic ? " · Alternative" : "");
      choice(n, info, year, n, classic);
    }
    offset += 100;
    if (offset < matches.length) {
      const next = button(results, "More results", () => {
        more();
        next.nextElementSibling?.focus();
        next.remove();
      });
    }
  }
  more();
  results.scrollTop = 0;
  results.hidden = false;
}
query.onfocus = () => {
  pause();
  browsing = !query.value;
  search();
};
query.onclick = () => {
  if (results.hidden) search();
};
query.oninput = () => {
  browsing = !query.value;
  search();
};
$("browse").onclick = () => {
  query.value = "";
  query.focus();
};
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !document.querySelector("dialog[open]")) {
    if (!results.hidden) {
      results.hidden = true;
      query.blur();
    } else selectEntity(null);
  }
  if (e.target === query && ["Enter", "ArrowDown"].includes(e.key)) {
    e.preventDefault();
    const first = results.querySelector("button");
    if (e.key === "Enter") first?.click();
    else first?.focus();
  }
});
document.addEventListener("pointerdown", (e) => {
  if (!e.target.closest("#lookup")) results.hidden = true;
});
$("lookup").onfocusout = (e) => {
  if (!$("lookup").contains(e.relatedTarget)) results.hidden = true;
};
const initial = new URLSearchParams(location.hash.slice(1));
byGovernment = initial.get("colors") === "government";
if (byGovernment && Object.hasOwn(forms, initial.get("focus"))) focusForm = initial.get("focus");
const requested = Number(initial.get("year"));
const validYear =
  Number.isInteger(requested) && requested !== 0 && requested >= -3400 && requested <= 2024;
if (validYear || initial.get("year") === "present")
  show(
    validYear ? requested : "present",
    initial.get("entity"),
    initial.has("entity"),
    initial.get("map") === "classic",
    initial.get("scope") === "life" && validYear
      ? lifespanFor(initial.get("entity"), requested)
      : null,
  );
else show(100, "Roman Empire");
