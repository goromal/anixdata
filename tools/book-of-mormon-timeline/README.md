# Book of Mormon timeline

Source for the Z-Page `data/z-pages/book-of-mormon-timeline/`. Edit here, then
rebuild; do not edit the generated `index.html`.

- `events.py`: the events, in order, and who held the plates.
- `template.html`: page markup, styles and script.
- `build.py`: resolves every reference to its paragraph in Folio and writes the
  page. It needs a running Folio with the book in it, and it stops if a
  reference is missing or a quote does not match the verse.

```bash
python3 build.py            # writes ../../data/z-pages/book-of-mormon-timeline/index.html
python3 build.py --audit    # also prints each linked phrase beside its verse
```

Folio gives a book new block ids if it is deleted and added again; rebuild the
page if that happens. The fonts are subsets of Faculty Glyphic and Alegreya Sans
(SIL Open Font License, included next to them).
