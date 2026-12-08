# Inkhaven Graduation Book (Cover & Print-Ready PDF Pipeline)

Everything for designing, typesetting, and producing print-ready PDFs for the **Inkhaven Graduation Book** (`6 × 9 in` trade paperback — Fall 2026, Residency III).

This directory pairs with the existing large-format poster package at the repo root (`lib.typ`) and the cover-generation skill in [`.agents/skills/essay-covers/`](../.agents/skills/essay-covers/SKILL.md).

## Why Typst for the printer PDFs?

Printers (Amazon KDP, IngramSpark, Mixam, Lulu, and local offset/digital presses) expect **two separate PDFs**:

1. **Wraparound cover PDF** (`inkhaven-book/cover.typ` + `inkhaven-book/tools/build_cover_pdf.py`) — a single landscape page (`back | spine | front`) sized to exact trim + spine + `0.125 in` outer bleed on all four sides.
2. **Book interior PDF** (`inkhaven-book/book.typ`) — single `6 × 9 in` pages with mirrored inside/outside margins, running headers, Table of Contents, and K-only black body text.

Using **Typst** (instead of raster Chromium screenshots or LaTeX) solves four print-production problems at once:

- **Vector typography at press resolution.** Titles, blurb, spine lettering, and diamond rules stay native vector outlines with embedded `Cormorant Garamond` and `Newsreader` font subsets (sharp at 1200–2400 dpi RIP resolution, rather than 300 dpi raster pixels).
- **Exact physical geometry and PDF boxes.** `build_cover_pdf.py` compiles exact dimensions in inches, writes `/TrimBox` and `/BleedBox` into the PDF, and refuses to print fold lines on press files (an explicit `--guides` flag renders a separate proof PDF with trim, spine-fold, and safe-zone overlays).
- **Seamless artwork with zero PDF transparency.** `build_cover_pdf.py` paper-normalises each 4K engraving and pre-multiplies it onto the exact flat cream ground (`#EEE4CF`) as an opaque PNG (>530 dpi at print size). No background rectangle seam, and no live alpha transparency that can mis-flatten on PDF/X RIPs.
- **Automatic interior → spine coupling.** The same Typst toolchain compiles the 42-essay interior (`inkhaven-book/book.typ`). Reading the compiled interior's exact page count feeds straight into `build_cover_pdf.py --pages <N> --stock <stock>` so the spine width is always exact.

## Quick start: compile a print-ready cover PDF

Requires [Typst](https://github.com/typst/typst/releases) (`>= 0.13`, tested with `0.15.1`) and [`uv`](https://docs.astral.sh/uv/).

```bash
# 1. Press-ready wraparound cover PDF (default 0.45 in spine, 0.125 in bleed, /TrimBox + /BleedBox):
uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful.pdf

# 2. Compute exact spine width from the compiled interior's page count + printer stock:
uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful-240p.pdf \
  --pages 240 --stock kdp-cream

# 3. Proof PDF + PNG preview showing trim (red), spine fold (blue), and 0.25 in safe zones (green):
uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful-proof.pdf \
  --guides --png inkhaven-book/out/faithful-proof.png

# 4. Native CMYK vector paper/ink (for IngramSpark / offset workflows):
uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful-cmyk.pdf \
  --color-mode cmyk
```

## Quick start: compile the 6 × 9 in book interior PDF

```bash
typst compile --root . --font-path inkhaven-book/fonts inkhaven-book/examples/sample-book.typ inkhaven-book/out/sample-book.pdf
```

To wire interior page count directly to the cover spine width:

```bash
# Compile interior, read exact page count, and build the matching cover PDF:
typst compile --root . --font-path inkhaven-book/fonts my-book.typ inkhaven-book/out/interior.pdf
PAGES=$(uv run --with pikepdf python3 -c "import pikepdf; print(len(pikepdf.open('inkhaven-book/out/interior.pdf').pages))")
uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/cover.pdf \
  --pages "$PAGES" --stock kdp-cream
```

## Printer specifications & PDF/X preflight

| Printer | Accepts Typst PDF directly? | Bleed (cover) | Interior pages | Spine caliper (`--stock`) | Notes |
|---|---|---|---|---|---|
| **Amazon KDP** | **Yes** (PDF 1.7, RGB or CMYK, embedded fonts) | `0.125 in` all sides | Even page count; no bleed for text-only | `kdp-cream` (`0.0025"/pg`) or `kdp-white` (`0.002252"/pg`) | Check KDP's online Cover Calculator once final page count is known. |
| **Mixam** | **Yes** (PDF 1.7 with `/TrimBox` + `/BleedBox`) | `0.125 in` all sides | Multiple of 4 recommended (`pad-to-multiple: 4`) | Confirm exact caliper with Mixam's spine calculator | Accepts sRGB or CMYK; converts to press profile automatically. |
| **IngramSpark** | Needs **PDF/X-1a:2001 CMYK** conversion | `0.125 in` all sides | Even page count | `ingram-cream` (`0.00225"/pg`), `ingram-white-50` (`0.002252"/pg`), `ingram-white-70` (`0.002347"/pg`) | Use `--color-mode cmyk` + Ghostscript PDF/X-1a pass below. Total ink coverage must stay ≤240% (our sepia ink `#2A231D` is ~131%). |
| **Hardcover / Casewrap** | Same workflow, larger wrap | `0.75 in` wrap (printer-specific) | Same interior | Use printer's exact casewrap template (`--spine-in` + `--bleed-in`) | Always verify against the printer's generated template PDF. |

### Converting a Typst PDF to PDF/X-1a:2001 CMYK (IngramSpark / offset)

Typst 0.15 supports native `cmyk(...)` vector colours and PDF 1.4–2.0 / PDF/A / PDF/UA, but does not yet natively emit PDF/X-1a:2001 or convert embedded raster PNGs from sRGB to CMYK. For printers that require strict **PDF/X-1a:2001**, build the default single-colourspace sRGB cover PDF (so both vector cream and pre-multiplied artwork border pass through the **same** ICC transform with zero seam) and convert with Ghostscript using your printer's CMYK ICC profile (e.g. `USWebCoatedSWOP.icc` or `GRACoL2006_Coated1v2.icc`):

```bash
gs -dPDFX -dBATCH -dNOPAUSE \
  -sProcessColorModel=DeviceCMYK \
  -sColorConversionStrategy=CMYK \
  -sOutputICCProfile=/path/to/USWebCoatedSWOP.icc \
  -dOverrideICC \
  -sDEVICE=pdfwrite \
  -o inkhaven-book/out/cover-pdfx1a.pdf \
  inkhaven-book/out/faithful.pdf
```

### Pre-press checklist before sending to the printer

- [ ] **Pick final cover design** — if picking a Round 4/5 1K draft, upscale its front & back art to 4K first (`uv run inkhaven-book/tools/upscale.py in.png inkhaven-book/generated/4k/out.png`) so `build_cover_pdf.py` reports ≥300 dpi.
- [ ] **Confirm final copy** — edit `header`, `title`, `subtitle`, `back_heading`, `blurb`, `spine_top`, `spine_bottom` in the design JSON (all text is vector-typeset; changes are free).
- [ ] **Lock interior page count & paper stock** — compile the full 42-essay interior, confirm final page count, and re-run `build_cover_pdf.py --pages <N> --stock <stock>` (or `--spine-in` from the printer's calculator).
- [ ] **Inspect `--guides` proof** — check that front/back text clears the green `0.25 in` safe zone and spine lettering sits well inside the blue spine folds.
- [ ] **Send the non-guides press PDF** — never upload the `--guides` PDF to the printer.
- [ ] **Barcode / ISBN** — intentionally omitted per author preference. Note that KDP adds a barcode box on the lower back cover unless you provide your own ISBN or use a non-KDP printer (Mixam / local press).

## Cover design catalog

Browse the contact-sheet boards directly in [`inkhaven-book/designs/boards/`](designs/boards/):

- **7 print-ready 4K designs** ([`print-board.jpg`](designs/boards/print-board.jpg), JSON specs in [`inkhaven-book/print/`](print/)):
  - `faithful` — cracked stitched classical bust (browser window, keyboard keys, page, quill) + nib-fingernail hand back
  - `scroll` — manuscript spiral rising from classical profile + writing nib-hand back
  - `inkwell` — open skull filled with ink and dipped quill + plate hand back
  - `pen-lighthouse` — fountain-pen lighthouse + full-stop hand back
  - `lighthaven` — lighthouse rising from cracked classical head + full-stop hand back
  - `open-lid` — hinged classical skull opening on pages + quill-on-book back
  - `mended-muse` — stitched female classical bust + nib-fingernail hand back
- **Round 4 1K drafts** ([`round4-board.jpg`](designs/boards/round4-board.jpg), specs in [`inkhaven-book/designs/`](designs/)): `janus`, `gold-seams`, `paper-head` (plus the 1K predecessors of `scroll`, `inkwell`, `pen-lighthouse`).
- **Round 5 far-tail variants (p ≤ 0.05)** ([`board-tail.jpg`](designs/boards/board-tail.jpg), specs in [`inkhaven-book/designs/round5/`](designs/round5/)): `tail-hourglass`, `tail-thirty-moons`, `tail-clock-head`, `tail-octopus`, `tail-hatching`, `tail-beehive` (with `back-tail-crane`).
- **Round 5 cute variants** ([`board-cute.jpg`](designs/boards/board-cute.jpg), specs in [`inkhaven-book/designs/round5/`](designs/round5/)): `cute-owl`, `cute-mouse`, `cute-bust`, `cute-hedgehog` (with sleeping-cat back).

See [`NOTES.md`](NOTES.md) for the full design history across rounds 1–5, [`print/print-urls.txt`](print/print-urls.txt) and [`designs/round5/urls.txt`](designs/round5/urls.txt) for hosted previews, and the [same.lens references board](https://samelens.hails.info/?p=col_035APEXvIP6vDEL32F7V9G).

## Directory layout

```text
inkhaven-book/
├── cover.typ               # Typst wraparound cover template (vector text, bleed, guides)
├── book.typ                # Typst 6x9 in graduation book interior template
├── examples/
│   └── sample-book.typ     # Compilable sample graduation book interior
├── fonts/                  # Cormorant Garamond, Newsreader, EB Garamond TTFs
├── tools/
│   ├── build_cover_pdf.py  # Primary CLI: compiles cover.typ -> press PDF (+ /TrimBox)
│   ├── wraparound.py       # Original headless-Chromium PNG renderer
│   ├── upscale.py          # Gemini 4K engraving re-renderer (emboss-cached)
│   ├── board.py            # Contact-sheet board tiler
│   └── round1..5.json      # Image generation specs for all rounds
├── designs/                # All 1K/v2/round5 design JSONs + boards/ contact sheets
├── print/                  # 7 print-ready 4K design JSONs (bleed: 0.125 in)
├── generated/              # Raw 1K (36) and 4k/ (15) generated sepia engravings
├── refs/                   # same.lens search queries, hits.tsv, and reference thumbs
└── NOTES.md                # Iteration log across rounds 1-5
```

## Generating new cover panels

This repo includes the full [`essay-covers`](../.agents/skills/essay-covers/SKILL.md) skill and scripts under `.agents/skills/essay-covers/` (used to generate the book covers after dropping the essay-specific 3-panel/landscape/no-text rules):

```bash
# Generate 1K engraving drafts from a JSON spec (requires GEMINI_API_KEY; cached via emboss):
uv run .agents/skills/essay-covers/scripts/generate_panels.py inkhaven-book/tools/round5.json inkhaven-book/generated/

# Re-render a chosen 1K engraving at 4K for 300+ dpi print:
uv run inkhaven-book/tools/upscale.py inkhaven-book/generated/front-tail-hourglass.png inkhaven-book/generated/4k/front-tail-hourglass.png
```
