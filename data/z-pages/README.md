# Z-Pages

HTML pages listed by the Z-Pages UI (`http://ats.local/z-pages/`). To add one,
put it in this directory as either:

- `<name>.html`, a single self-contained page, or
- `<name>/index.html`, a page with its own assets next to it (use relative links).

Nothing else needs registering. The list is built from each page's `<head>`:

- `<title>`: the name shown in the list (the file name if there is no title).
- `<meta name="description" content="...">`: optional line shown under the title.

The search bar matches the title, description and file name. Pages keep their own
styling; only a Home button is added, so each page needs a closing `</body>` tag.

A new page goes live once the `anixdata` input in `anixpkgs` is updated and the
machine is upgraded.
