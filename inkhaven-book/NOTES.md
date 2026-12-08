# Inkhaven graduation book cover (Fall 2026, residency III)

Wraparound back | spine | front, 6x9 in trim at 300 dpi (3735x2700 px, spine 0.45 in, no bleed).
Format follows the author's second mock-up (engraved cracked classical head; "On Finishing" back).

- `tools/round1.json`: generation specs (gemini-3-pro-image, 1K, via essay-covers generate_panels.py).
- `tools/upscale.py`: re-renders a chosen engraving at 4K (same picture, finer line work). Cached.
- `tools/build_cover_pdf.py`: typesets the cover in Typst (`inkhaven-book/cover.typ`) to a print-ready
  vector PDF with embedded fonts, exact trim/bleed boxes, and optional proof guides.
- `tools/wraparound.py design.json out.png`: original HTML/CSS renderer via headless Chromium.
- `tools/board.py`: tiles finished covers.
- `designs/*.json`: one per design; `faithful-print` uses the 4K art.

Round 1 (2026-12-07): four wraparound designs generated from the second mock-up format.
Placeholders: ISBN digits (978000030421 + check digit 6), spine width, no bleed.

## Author feedback and later rounds (2026-12-07)

- Round 2: "simplify": no roots or cables, fewer objects in each head (`tools/round2.json`, `*-simple`).
- The quill hand: index fingernail is a fountain-pen nib, no held quill (`back-hand-nib-raised`).
- "Don't have the background colour difference / the glow": the glow is gone from
  `wraparound.py`; the cover is one flat cream. Don't reintroduce a vignette.
- Round 4 (`tools/round4.json`): six new designs, mostly using same.lens finds as style refs:
  scroll, inkwell, pen-lighthouse, janus, gold-seams, paper-head (`designs/*.json`, 1K drafts).
- same.lens references board: https://samelens.hails.info/?p=col_035APEXvIP6vDEL32F7V9G
- Every 4K re-render lives in `generated/4k/`. The v2 designs (Faithful, Lighthaven,
  Open lid, Mended muse) are 4K; round 4 is 1K until one is picked.
- Print files (`print/*.json` → `print/*.png`, URLs in `print/print-urls.txt`): seven designs
  with 4K art and `bleed: 12.5` (0.125 in per side), 3810x2775 px. Scroll's art box was lowered
  so its spiral clears the header.
- Waiting on the author for three things: the pick, the real ISBN (`isbn` key, 12 digits; the
  check digit is computed), and the page count and paper (`spine_w` in CSS px, 100 per inch).
- `upscale.py`'s cached function is fenced with `# fmt: off`: its source is the emboss key.
- Author: "Drop the ISBN number". The barcode and `isbn` key are gone from `wraparound.py`;
  every draft and print file was re-rendered without them. Still open: the pick, and the page
  count and paper (`spine_w`).
- Round 5 ("more aggressive variants 0.05 and below", then "try some cute variants too"):
  `tools/round5-build.py` writes `tools/round5.json` (12 images, \$1.40). Drafts and boards in
  `designs/round5/` (URLs in `designs/round5/urls.txt`). Tail: hourglass 0.05, thirty moons 0.03,
  clock head 0.02, octopus 0.01, hatching 0.002, beehive 0.001; new back `back-tail-crane`.
  Cute: owl, mouse, bust, hedgehog, with `back-cute-cat` (needs `back_box` [70,130,460,390]).
  Budget after round 5: \$8.43 of \$10.
