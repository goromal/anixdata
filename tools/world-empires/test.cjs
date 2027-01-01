// Run with Node and playwright-core. See README.md for optional environment variables.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

async function test() {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on("pageerror", (e) => {
      console.error(e.message);
      errors.push(e.message);
    });
    page.on("requestfailed", (req) => errors.push(req.url()));
    page.setDefaultTimeout(15000);
    await page.goto(
      process.env.ATLAS_URL ||
        pathToFileURL(path.resolve(__dirname, "../../data/z-pages/world-empires/index.html")).href,
    );
    const waitYear = (y) => page.waitForFunction((year) => current === year, y);
    async function jump(year) {
      await page.click("#date");
      await page.selectOption("#era", year < 0 ? "BCE" : "CE");
      await page.fill("#year", String(Math.abs(year)));
      await page.click("#go button");
      await waitYear(year);
    }
    async function search(term, expected) {
      await page.fill("#query", term);
      await page.press("#query", "Enter");
      await page.waitForFunction(
        (n) =>
          document.querySelector("#facts h2")?.textContent === n &&
          !document.getElementById("detail").hidden,
        expected,
      );
    }
    await page.waitForSelector("#facts h2");
    assert.equal(await page.textContent("#facts h2"), "Roman Empire");
    assert.match(await page.textContent("#facts"), /91 – 105 CE/);
    assert.equal(await page.locator("#facts p").count(), 2);
    assert.match(await page.textContent("#population"), /–.*M/);
    await page.click("#compare");
    await page.waitForFunction(() => alternative);
    assert.match(await page.textContent("#facts"), /Mesopotamia/);
    await page.click("#compare");
    await page.waitForFunction(() => !alternative);
    await page.click('#labels [data-name="Han dynasty"]');
    assert.equal(await page.textContent("#facts h2"), "Han dynasty");
    assert.equal(await page.locator("#facts p").count(), 2);
    assert.match(await page.getAttribute(".credit a", "href"), /oldid=\d+$/);
    const fillFor = (n) => page.locator('#areas [data-name="' + n + '"]').getAttribute("fill");
    const regular = await fillFor("Roman Empire");
    await page.click("#scheme");
    assert.notEqual(await fillFor("Roman Empire"), regular);
    assert.equal(await page.textContent("#government"), "Monarchy");
    await page.click('#key [data-code="M"]');
    assert.match(page.url(), /colors=government/);
    await page.reload();
    await page.waitForSelector('#key [data-code="M"][aria-pressed="true"]');
    // The later Han run must neither rewind across the gap nor advance past
    // the inclusive end, even when the end is between world snapshots.
    await page.click("#lifespan");
    await waitYear(30);
    assert.equal(await page.isDisabled("#prev"), true);
    assert.match(page.url(), /scope=life/);
    await page.click("#play");
    await page.reload();
    await page.waitForSelector("#lifeHeader");
    assert.equal(await page.evaluate(() => !!timer), false);
    assert.equal(await page.textContent("#lifeName"), "Han dynasty");
    await page.click("#lifeDates button:last-child");
    await waitYear(237);
    await page.click("#prev");
    await page.waitForFunction(() => current < 237);
    await page.click("#play");
    await waitYear(237);
    assert.equal(await page.isDisabled("#next"), true);
    assert.equal(await page.evaluate(() => !!timer), false);
    assert.match(await page.textContent("#lifespan"), /Replay/);
    await page.click("#play");
    await waitYear(30);
    await page.click("#lifespan");
    await page.click("#worldTimeline");
    assert.doesNotMatch(page.url(), /scope=life/);
    assert.equal(await page.evaluate(() => selected), "Han dynasty");
    assert.deepEqual(await page.evaluate(() => lifespanFor("Han dynasty", -1)), {
      name: "Han dynasty",
      first: -206,
      last: 13,
    });
    await page.evaluate(() => show(100, "Han dynasty"));
    await page.click('#key [data-code=""]');
    await page.click("#scheme");
    assert.equal(await fillFor("Roman Empire"), regular);
    await page.click("#close");
    await page.click("#world");
    await page.click("#dates button:last-child");
    await waitYear("present");
    const brazil = await page.locator('#areas [data-name="Brazil"]').boundingBox();
    await page.mouse.click(brazil.x + brazil.width * 0.45, brazil.y + brazil.height * 0.29);
    assert.match(await page.textContent("#facts"), /Brasília|Brasilia/);
    assert.match(await page.textContent("#facts p"), /Brazil/);
    await page.click("#society button");
    assert.match(await page.textContent("#method"), /UN projection for 2026/);
    assert.equal(await page.textContent("#government"), "Republic");
    await page.click("#lifespan");
    await waitYear(1987);
    assert.equal(await page.textContent("#lifeName"), "Republic of Brazil");
    await page.click("#close");
    assert.equal(await page.evaluate(() => !timer && !lifetime && timeline() === years), true);
    await page.click("#dates button:last-child");
    await waitYear("present");
    await page.click("#sources");
    await page.keyboard.press("Escape");
    await search("British Empire", "British Empire");
    assert.ok((await page.locator("#areas .chosen").count()) > 5);
    assert.match(await page.textContent("#facts"), /26,426,535/);
    await page.getByRole("button", { name: "British Raj", exact: true }).click();
    assert.equal(await page.textContent("#facts h2"), "British Raj");
    await page.click("#browse");
    assert.ok(await page.isVisible("#results"));
    await page.keyboard.press("Escape");
    await page.click("#eras button:first-child");
    await waitYear(-3400);
    await page.click("#next");
    await waitYear(-3200);
    await page.click('#labels circle[data-name="Uruk"]');
    assert.equal(await page.textContent("#facts h2"), "Uruk");
    assert.equal(await page.isVisible("#lifespan"), false);
    await page.click("#play");
    await waitYear(-3000);
    await page.click("#play");
    await page.evaluate(() => show(1949, "Republic of Costa Rica"));
    assert.match(await page.textContent("#method"), /HYDE/);
    await page.evaluate(() => show(1950, "Republic of Costa Rica"));
    assert.match(await page.textContent("#method"), /UN estimate for 1950/);
    await page.evaluate(() => show(1914, "British Empire"));
    assert.match(await page.textContent("#society"), /Mapped group/);
    // Advance through each repaired gap with the country selected. A missing
    // polygon would clear the selection even if the old facts remained in DOM.
    for (const [name, start, end, transitions] of [
      [
        "Mexico",
        1913,
        1919,
        { 1913: "Military rule", 1914: "Rival governments", 1915: "Republic" },
      ],
      ["Republic of El Salvador", 1979, 1991, { 1979: "Military rule", 1982: "Republic" }],
    ]) {
      for (const government of [false, true]) {
        await page.evaluate(
          ([n, y, g]) => {
            setScheme(g);
            return show(y, n);
          },
          [name, start - 1, government],
        );
        let form = "Republic";
        for (let y = start - 1; y <= end + 1; y++) {
          await page.evaluate((year) => show(year), y);
          assert.equal(await page.evaluate(() => selected), name);
          assert.ok(await fillFor(name));
          assert.equal(
            (await page.textContent(".eyebrow")) === "Reconstructed outline",
            y >= start && y <= end,
          );
          assert.match(await page.textContent("#population"), /–.*M/);
          form = transitions[y] || form;
          assert.equal(await page.textContent("#government"), form);
        }
      }
    }
    await page.evaluate(() => show(1914, "Mexico", false, true));
    assert.doesNotMatch(await page.textContent("#facts"), /Reconstructed outline/);
    await page.evaluate(() => show(1990, "State of Kuwait"));
    assert.equal(await page.evaluate(() => Boolean(layer["State of Kuwait"])), false);
    await page.evaluate(() => setScheme(false));
    await page.evaluate(() => show(1875, "Ottoman Empire"));
    await page.click("#scheme");
    const imperial = await fillFor("Ottoman Empire");
    await page.click("#next");
    await waitYear(1876);
    assert.equal(await page.textContent("#government"), "Constitutional monarchy");
    assert.notEqual(await fillFor("Ottoman Empire"), imperial);
    await page.evaluate(() => show(1878, "Ottoman Empire"));
    assert.equal(await fillFor("Ottoman Empire"), imperial);
    await page.evaluate(() => show(1908, "Ottoman Empire"));
    assert.equal(await page.textContent("#government"), "Constitutional monarchy");
    await page.click("#scheme");
    await jump(1250);
    await page.click('#labels [data-name="Mongol Empire"]');
    assert.match(await page.textContent("#facts"), /1250 – 1259 CE/);
    await page.click("#facts summary");
    assert.match(await page.textContent("#facts details"), /Oghul Qaimish/);
    assert.equal(await page.locator(".bars button").count(), 12);
    await page.click(".bars button:first-child");
    await waitYear(1206);
    await page.click(".years button:last-child");
    await waitYear(1210);
    await page.reload();
    await waitYear(1210);
    assert.equal(await page.textContent("#facts h2"), "Mongol Empire");
    await jump(1257);
    await page.click("#next");
    await waitYear(1260);
    await jump(-1);
    await page.click("#next");
    await waitYear(1);
    await page.setViewportSize({ width: 390, height: 844 });
    await search("Achaemenid Empire", "Achaemenid Empire");
    assert.equal(await page.locator("#facts p").count(), 2);
    assert.match(await page.textContent("#facts p:last-of-type"), /satraps/);
    const height = await page.locator("#facts").evaluate((e) => e.clientHeight);
    await page.click("#expand");
    assert.ok((await page.locator("#facts").evaluate((e) => e.clientHeight)) > height);
    await page.click("#expand");
    await search("Akkad", "Akkadian Empire");
    assert.equal(await page.textContent("#date"), "2300 BCE");
    await page.click("#focus");
    await page.click("#next");
    await waitYear(-2250);
    assert.equal(await page.isVisible("#detail"), true);
    await jump(720);
    assert.equal(await page.isVisible("#detail"), false);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
    await page.evaluate(() => show(1980, "Republic of El Salvador", true));
    await page.click("#focus");
    const outline = await page.locator("#areas .chosen").boundingBox();
    const label = await page.locator("#labels text.selected").boundingBox();
    assert.ok(label.y >= outline.y + outline.height || label.y + label.height <= outline.y);
    await page.click("#date");
    await page.selectOption("#otherDates", "1500");
    await page.waitForFunction(() => current === 1500 && alternative);
    await page.evaluate(async () => {
      await Promise.all([show(1700), show(-300), show(1914)]);
    });
    await waitYear(1914);

    await page.click("#scheme");
    const report = await page.evaluate(async () => {
      const problems = [];
      const seen = new Set(),
        secondary = new Set();
      const covered = new Set();
      for (const [title, revision, ...paragraphs] of summaries.articles) {
        if (
          !title ||
          !Number.isInteger(revision) ||
          ![1, 2].includes(paragraphs.length) ||
          paragraphs.some(
            (p) => !p.trim() || /\bmay (also )?refer to:\s*$|\[citation needed\]|==|\n/.test(p),
          )
        )
          problems.push(title);
      }
      const popNames = new Set(),
        missingGovernment = new Set();
      function checkMetrics(n, i) {
        const [code] = governmentFor(n);
        const [estimate, note] = populationFor(n, i);
        if (!forms[code] || !estimate || /NaN|undefined|Infinity/.test(estimate + note))
          problems.push([current, n, code, estimate]);
        if (estimate !== "Unknown" && estimate !== "Disputed") popNames.add(n);
        if (code === "?") missingGovernment.add(n);
        if (!alternative && current === "present" && estimate === "Unknown") problems.push(n);
        const polygon = document.querySelector('#areas [data-name="' + CSS.escape(n) + '"]');
        if (polygon && polygon.getAttribute("fill") !== forms[code][1])
          problems.push([current, n, "color"]);
      }
      const checks = {
        "-3200": ["Sumer", "Elam"],
        "-2300": ["Akkadian Empire", "Indus Valley civilization", "Old Kingdom of Egypt"],
        720: ["Umayyad Caliphate", "Tang dynasty", "Byzantine Empire"],
        1250: ["Mongol Empire", "Southern Song", "Mali Empire", "Khmer Empire"],
      };
      for (const y of years) {
        await show(y, null);
        if (current !== y || !$("areas").children.length) problems.push(y);
        for (const name of checks[y] || []) if (!layer[name]?.path) problems.push([y, name]);
        for (const [name, item] of Object.entries(layer)) {
          seen.add(name);
          checkMetrics(name, item);
          if (articleFor(name, item) || profiles[name]) covered.add(name);
          else problems.push([name, y, "missing summary"]);
          if (!item.point.every(Number.isFinite) || !name.trim()) problems.push(name);
          if (item.qid && (!(item.start <= y && item.end >= y) || !item.wiki || !item.today.length))
            problems.push([name, y]);
          if (readingFor(item)) secondary.add(name);
          if (!item.path) {
            selectEntity(name, true);
            if (!$("facts").textContent.includes(name)) problems.push(name);
          }
        }
        for (const name of Object.keys(chronology.sites[y] || {}))
          if (!layer[siteNames[name] || name]?.site) problems.push([name, y]);
        const name = Object.keys(layer).find((n) => profiles[n]) || Object.keys(layer)[0];
        selectEntity(name, true);
        if (!$("facts").textContent || $("map").clientHeight < 100) problems.push(y);
        if (!atlas.names[y] || y === "present") continue;
        await show(y, null, false, true);
        if (JSON.stringify(Object.keys(layer)) !== JSON.stringify(atlas.names[y])) problems.push(y);
        for (const [name, item] of Object.entries(layer)) {
          seen.add(name);
          checkMetrics(name, item);
          if (articleFor(name, item) || profiles[name]) covered.add(name);
        }
        if ([1500, 1994].includes(y)) {
          const title = articleFor("Congo", layer.Congo)[0];
          if (title !== (y === 1500 ? "Kingdom of Kongo" : "Republic of the Congo"))
            problems.push(title);
        }
        for (const n of networks.filter((n) => n.years.includes(y))) {
          selectEntity(home(n, y), true);
          if (!document.querySelectorAll("#areas .chosen").length) problems.push([y, n.title]);
        }
      }
      for (const n of Object.keys(profiles)) if (!seen.has(n)) problems.push(n);
      for (const n of allNames) {
        const [y, classic] = target(n);
        if (!Object.hasOwn(await loadMap(y, classic), n)) problems.push([n, y]);
      }
      return {
        maps: years.length,
        alternatives: Object.keys(atlas.names).length - 1,
        entries: seen.size,
        profiles: Object.keys(profiles).length,
        withSummaries: covered.size,
        withPopulation: popNames.size,
        everUnclassified: missingGovernment.size,
        secondary: secondary.size,
        problems,
      };
    });
    console.log(report);
    assert.deepEqual(report.problems, []);
    assert.ok(report.withPopulation >= 0.97 * report.entries);
    assert.ok(report.withSummaries >= 0.97 * report.entries);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}
test().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
