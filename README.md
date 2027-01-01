# LenaOffice

LenaOS's office suite: LenaWord, LenaSheet, LenaSlides,
LenaDraw, LenaBase, LenaMath and LenaCalc. Single-file HTML
editors, offline, no telemetry, no phone-home.

Version: v1.06 (1 Jan 2027), LibreOffice referee fixes. Native format is OpenDocument
(.odt/.ods/.odp/.odg/.odb/.odf) — Save keeps everything;
File → Export As makes interchange copies (DOCX, XLSX, PPTX,
PDF, Markdown, RTF, HTML, CSV/TSV, SVG, MathML and more,
per editor). See `HONEST-LIMITS.md` for what is not claimed:
macros are never run, complex Office documents are
best-effort, scanned PDFs need OCR (not included).

## Layout

- `payload/` — the editors exactly as shipped in the Linux
  .deb and Windows zip (`LenaWord.html`, `sheet.html`,
  `slides.html`, `draw.html`, `base.html`, `math.html`,
  `calc.html`, launcher `index.html`, icons).
- `build.py` — builds the .deb, Windows zip and apt pool.
- `windows/` — NSIS installer script and per-user
  PowerShell install fallback.

Linux install: signed apt repository,
https://hipparchus2000.github.io/linux/

## Licence

MIT — see `LICENSE`.

## LenaOS aggregation

LenaOS aggregates this repository at a pinned tag/commit,
never floating `main`. See `AGGREGATION.md`.
