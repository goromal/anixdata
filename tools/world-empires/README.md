# Empires of the World

Open `data/z-pages/world-empires/index.html` directly or use the Z-Pages
directory. There are no API keys, external map tiles or runtime data services.
The fonts come from the adjacent Book of Mormon timeline. External reading
links need a network connection.

Click the date to enter any year between 3400 BCE and 2024 CE. The slider
advances between changes in source coverage and selected comparison dates.
The present-day reference map is separate. A URL fragment can open a specific
view, for example `#year=1250&entity=Mongol+Empire`, `#year=-2300` or
`#year=1279&map=classic`. The source switch appears only at dates with two
maps. Search covers both series, including names unique to either one.

Choose **Play lifespan** on an entry to rewind to its first continuous
appearance and play through the last year of that run. The timeline,
arrows and slider stay inside the run until you choose **World timeline**,
close the selection or navigate elsewhere. A link such as
`#year=1250&entity=Mongol+Empire&scope=life` opens the focused timeline paused.

The run joins adjacent primary records under the same atlas name, including
the transition from 1 BCE to 1 CE. It uses the normal timeline steps plus
the exact start and end years. It stops at any gap, regardless of how short.
These are dates of map coverage. A profile may give different historical dates.
Comparison entries can switch to a primary run with the same name and year.
Present-day matches use the 2024 record by Wikidata ID, including the four
regime aliases used by the population builder. Isolated snapshots and records
covering just one year have no playback button.

## Rebuilding the maps

Edit the HTML, CSS, map interactions, application controls and profiles in
the page directory. Only `atlas.js`, `chronology.js`, `readings.js` and
`maps/` are generated. With Python 3.13 and Shapely 2.2.0 installed, run
from the anixdata root.

```sh
cache=../../data/world-empires-cache
python -B tools/world-empires/build.py "$cache"
```

This downloads the pinned GeoJSON layers into an external cache and verifies
the Cliopatria archive digest. Use a fresh cache when changing revisions.
The build also downloads the license for Historical Basemaps. Remove obsolete
period files if changing the block size or list of dates. Include regenerated
files with changes to the generator.

The secondary reading index has its own refresh cycle. The December 19,
2026 export has SHA-256
`ababb7f725a13be785a6a9662c0dd7a852ac9288b3326989bf6cf3f8e20cdaae`.
The download URL is mutable. Review changed matches and dates before adopting
a newer edition. The checked-in extract works independently of the download.

```sh
curl -fL https://worldempires.co.uk/downloads/world-empires.json -o "$cache/world.json"
python -B tools/world-empires/readings.py "$cache" "$cache/world.json"
```

## Sources and interpretation

- Principal series from Bennett et al., [Cliopatria](https://doi.org/10.1038/s41597-025-04516-9),
  [v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The generator reads all 508 start dates. It preserves inclusive FromYear
  and ToYear dates, mapping end year 0 to 1 BCE. Two separate reconstructions
  are described below. Period files hold all records applicable to a block of
  16 steps. Cross-period records repeat so a link loads just one block.
  The catalog includes 16 extra dates for comparison and site annotations.
- The 11,504 individual records exclude RELATION rows and parenthesized
  aggregate outlines. We keep MemberOf groupings and aggregate area
  records. The loader displays simplified individual geometries, with
  smaller regions above larger ones. Overlapping claims, changing group
  membership, schematic outlines and competing chronologies are present.
  Areas come from the unsimplified source's Area attribute. Do not sum
  them. Bars show consecutive records at equal spacing, including gaps
  between recorded periods. Their heights compare mapped area, not elapsed
  time. Labels and IDs can represent different regimes over time.
- Selected sites in 3200 and 2300 BCE, 720 and 1250 CE supplement the
  polygons. Keep SITES in build.py synchronized with the descriptions in
  profiles.js and the label mapping in app.js. Markers can indicate a
  representative place even when a capital's precise location is unknown.
- Supplemental reading fields from [World Empires](https://worldempires.co.uk/data)
  (worldempires.co.uk, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
  The extract uses only entries with a bibliography, a matching Wikipedia
  article and an overlapping date range. Ambiguous matches need a unique
  name match. The generator converts astronomical years to signed BCE years.
  Rulers and capitals are shown only within their own recorded years and
  the linked entry's dates. These AI-compiled notes are labeled separately.
  A match is not independent verification. Original historical profiles
  retain their own reading links.
- Alternative layers derive from André Ourednik and contributors'
  [Historical Basemaps](https://github.com/aourednik/historical-basemaps/tree/2bc211ee968eef5706857a171e68c199ae47c80f).
  The adapted alternative maps and their catalog are distributed under GPLv3.
  See `data/z-pages/world-empires/maps/LICENSE.txt`. The linked revision
  contains the original GeoJSON. The generator filters generic subsistence
  zones, corrects selected anachronisms and merges names within each date.
  The four alternative imperial networks combine SUBJECTO with explicit
  additions in profiles.js. Their coverage is illustrative.
- The [Natural Earth 5.1.2](https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2)
  50m land, river, populated places and admin-0 data are public domain.
  The present map uses that edition's boundaries and capital designations.
  Switzerland in 1994 and 2010 on the alternative maps uses Natural Earth
  because those source layers contain only a small fragment.
- We repair invalid geometries and simplify outlines. SVG coordinates
  scale longitude by 10 and latitude by −12. Some small features collapse
  to points. Modern overlaps give up to six geographic examples using the
  largest intersections over 0.5% in degree space. The principal series
  uses generalized coastlines for these intersections. Use these maps
  for orientation only.

## Entity summaries

The atlas ships with the text. It never contacts Wikipedia to render a selection.
Original profiles and source links live in `profiles.js`. The separate
`summaries.js` collection contains adapted English Wikipedia text by Wikipedia
contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Each record stores its article title and revision ID. Follow the credit to
`https://en.wikipedia.org/w/index.php?oldid=ID` and use the page history for
author details. This license applies to those adaptations, including the
individual descriptions based on the Eighteen Kingdoms division table.

`summary-links.tsv` maps the source labels to article titles. Primary keys combine
the map name and Cliopatria article identifier so changing dynasties can have
different readings. Present-day names and imperial networks are separate.
For alternative maps, use the first matching upper year bound for a label.
For example, Congo switches from the Kingdom of Kongo to the Republic of the
Congo. Some matches describe the parent state, people or wider region.
A number of labels on the comparison maps lack a clear match, especially
collective labels and variant spellings. Leave these out until identified.

To refresh, run these commands from the repository root with Python 3 and curl.

```sh
cache=$(mktemp -d)
python tools/world-empires/summaries.py "$cache"
```

The fetcher batches introductory extracts from the MediaWiki API, and requests
additional text for short leads. Reuse the same cache directory to resume or
rebuild offline. A fresh download follows current revisions. Review redirects,
article identity, the corrections for malformed extracts, and changed text
before publishing a refresh. The generator removes pronunciation guides and
other parentheticals, selects complete sentences, and breaks longer passages
into two paragraphs. Short leads may include material from history, geography,
language and culture sections. These excerpts provide background across time.
The selected year controls the map and dated facts.

## Population and government

Choose Government to show the legend. Select a category to emphasize matching
outlines and markers. All clears the highlight. Year, source, palette and
highlight are shareable, for example
`#year=1876&entity=Ottoman+Empire&colors=government&focus=C`. The slider includes
government transitions even when no boundaries move.

Run the map and summary builders first. The following commands use the same
atlas cache as the map builder. Install numpy, rasterio and netCDF4 in addition
to the map dependencies. Allow about 6 GB of free cache space.

```sh
mkdir -p "$cache/research/metrics" "$cache/research/bios"
python tools/world-empires/populations.py "$cache"
python tools/world-empires/governments.py "$cache/research/metrics"
```

The population builder sums people in each original mapped polygon on
[HYDE 3.3](https://doi.org/10.24416/UU01-94FNH0) grids from Kees Klein Goldewijk
and Arthur Beusen, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
It uses the [pastclim mirror](https://zenodo.org/records/23208896), verifies the
NetCDF file and caches its nonnegative population grids on disk. Small regions
use subcell sampling. The browser interpolates between adjacent dates within
one footprint. The last grid is 2023. The 0 epoch is an interpolation anchor.
The atlas applies the global scenario A margins in
[Klein Goldewijk et al. 2017, section 5](https://doi.org/10.5194/essd-9-927-2017)
to local aggregates and rounds outward. The resulting bands are illustrative.
Uncertainty in borders, population distribution and historical sources can
be much larger. The population inside a cultural area includes all residents.
Before 1950 linked groups are summed with an overlap caveat. No value is
inferred for unresolved cells. Separate site and census sources are in
`society.js`.

[UN WPP 2024 via Our World in Data](https://ourworldindata.org/grapher/population-with-un-projections)
supplies annual estimates through 2023 and medium projections thereafter.
The primary layer uses matched Wikidata IDs from 1950 when the current and
mapped country overlap more than 82% of both shapes in map coordinates.
There are exceptions for small islands and four alternate identifiers.
The present layer uses the 2026 projection or the dated Natural Earth estimate.
These single estimates are shown as rounded bands with the exact figure in
the notes. Refresh the cached CSV only after checking the release and columns.

The government builder queries non-deprecated [P122](https://www.wikidata.org/wiki/Property:P122)
and [P31](https://www.wikidata.org/wiki/Property:P31) statements (Wikidata, CC0).
Dated editorial rules handle institutions and transitions that a single label
would miss. Historical titles and source affiliations supply other classifications.
An entry gets one color, so overlapping forms of rule and changes within a year
are simplified. Government mode is a guide to institutions, not a measure of
democracy. People and cultures can have several political systems. The present
classification is a separate 2024 reference. Unclassified covers unresolved
cases. Reuse the download cache to reproduce a build and review any changes to
Wikidata claims before releasing a refresh.

## Auditing gaps

Run the audit against the pinned archive to regenerate the download in Sources.

```sh
python tools/world-empires/audit_gaps.py "$cache" > data/z-pages/world-empires/gap-audit.tsv
```

The audit examines all 11,504 individual Cliopatria rows before reconstruction.
It looks for breaks between occurrences of the same normalized name, Wikidata
ID, Seshat ID or exact geometry. It merges checks with identical endpoints.
The 1,236 rows include overlapping intervals. Geometry alone can reappear
after an ordinary border change. Different states can also share a label or ID.
The audit cannot find missing first or last appearances.

For each break, intersect the two surrounding outlines. At every change of
coverage inside the gap, measure how much of that intersection the union of
other active polygons covers. Percentages use unsimplified map coordinates
for screening. Disjoint footprints have no percentage. The last fields give
a year of minimum coverage, the largest overlapping entry then, and the action
taken in this atlas. Negative years are BCE. Alternative maps are independent
snapshots and do not contribute to the percentages.

Of 400 name gaps, 352 retain at least 95% coverage throughout. Five have equal
outlines and less than 1% coverage throughout. Only Mexico (1913–1919) and
El Salvador (1979–1991) receive separately labeled national outlines, with
Library of Congress references in the panel. The atlas shows no faction
boundaries. Rebuild both population and government data after changing these
records. The other three remain open for review.

- Great Mongol State, 1920–1921. [Occupation and revolution](https://tile.loc.gov/storage-services/public/gdcmassbookdig/mongoliacountrys00word_0/mongoliacountrys00word_0.pdf#page=83)
  make extending the khanate across both years misleading.
- Bamana Empire, 1757–1768. [Disputed succession in Ségou](https://repository.out.ac.tz/407/1/Vol_5._Africa_from_the_Sixteenth_to_the_Eighteenth_Century_editor_B.A.OGOT%28FILEminimizer%29.pdf#page=339)
  leaves the extent of centralized control uncertain.
- Early Balinese Kingdoms, 1236–1284. The shared label groups kingdoms.
  The audit alone cannot establish continuity of rule or a common frontier.

## Browser tests

Make `playwright-core` available to Node and set `CHROMIUM` to a Chromium
executable if Playwright has no bundled browser. Run
`node tools/world-empires/test.cjs`. Optionally set `ATLAS_URL` to the
generated Z-Pages page URL to test the packaged copy. The test checks
selection by label, polygon and point, date entry, search destinations,
linked territories, playback, mobile sizing, deep links, secondary data,
the four formerly point-only dates and every map in both series.
