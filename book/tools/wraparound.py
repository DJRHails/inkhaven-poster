# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.3.5", "pillow==12.0.0"]
# ///
"""Typeset the Inkhaven graduation book's wraparound cover: back | spine | front.

Usage: uv run wraparound.py design.json out.png

``design.json`` holds ``front_art`` and ``back_art`` (generated engravings on plain cream paper)
and optional overrides of any key in ``DEFAULTS``. Each engraving is normalised so its paper
reads as white, cropped to its ink, and multiplied onto one flat cream ground (no glow or
vignette: the author wants a single, even background), so every generated image lands on the
same paper. All text is set in HTML/CSS and
rendered by headless Chromium at 300 dpi for a 6x9 in trim (1800x2700 px per cover panel).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent
BOOK_DIR = TOOLS.parent
FONTS_DIR = BOOK_DIR / "fonts"


def find_chrome() -> str:
    """Locate a Chromium / Chrome executable for headless screenshot rendering."""
    if env := os.environ.get("CHROME"):
        return env
    for candidate in (
        "/opt/ms-playwright/chromium_headless_shell-1223/chrome-headless-shell-linux64/chrome-headless-shell",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if Path(candidate).exists():
            return candidate
    for name in ("chromium", "chromium-browser", "google-chrome", "chrome"):
        if found := shutil.which(name):
            return found
    for root in (Path("/opt/ms-playwright"), Path.home() / ".cache/ms-playwright"):
        if root.exists():
            for hit in sorted(root.rglob("chrome-headless-shell")):
                if hit.is_file() and os.access(hit, os.X_OK):
                    return str(hit)
    raise FileNotFoundError(
        "No Chromium executable found. Set CHROME=/path/to/chrome or use build_cover_pdf.py (Typst)."
    )
SCALE = 3  # CSS px per print px: a 600x900 CSS panel renders at 1800x2700 (6x9 in at 300 dpi)
PANEL_W, PANEL_H = 600, 900
PAPER_WHITE_POINT = (
    0.93  # generated paper shades a few % around its corner colour; lift it all
)
EDGE_FADE = 60  # source px

DEFAULTS = {
    "spine_w": 45,  # CSS px; 45 -> 135 px -> 0.45 in, roughly a 200-page book on cream stock
    "bleed": 0,  # CSS px of flat paper added on every side; 12.5 = 0.125 in (KDP, IngramSpark)
    "paper": "#EEE4CF",
    "ink": "#2A231D",
    "header": "The Inkhaven Residency · III",
    "title": "Inkhaven",
    "subtitle": "The Graduation Book · Fall 2026",
    "back_heading": "On Finishing",
    "blurb": (
        "For thirty days, forty-two writers at Lighthaven published a post before every "
        "midnight. A mind is changed by that. This book keeps one essay from each of them."
    ),
    "spine_top": "III",
    "spine_bottom": "MMXXVI",
    "front_box": [20, 40, 560, 640],  # x, y, w, h of the front engraving's box, CSS px
    "back_box": [130, 30, 340, 470],
}


def fade_edges(img: np.ndarray) -> np.ndarray:
    """Fade the outer EDGE_FADE px towards white, so no paper rectangle shows once multiplied."""
    h, w = img.shape[:2]
    ys = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    xs = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    weight = np.clip(np.minimum(ys, xs) / EDGE_FADE, 0, 1)[..., None]
    return 255.0 - (255.0 - img) * weight


def ink_layer(src: Path, out: Path) -> Path:
    """Divide out the paper colour so paper is white, then crop to the ink's bounding box."""
    img = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    corners = np.concatenate(
        [img[:40, :40], img[:40, -40:], img[-40:, :40], img[-40:, -40:]]
    )
    paper = np.median(corners.reshape(-1, 3), axis=0)
    norm = np.clip(img / paper * 255.0 / PAPER_WHITE_POINT, 0, 255)
    norm = fade_edges(norm)
    dark = norm.min(axis=2) < 225
    ys, xs = np.nonzero(dark)
    if len(ys) == 0:
        raise ValueError(f"{src}: no ink found against paper {paper}")
    pad = 12
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, img.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, img.shape[1])
    Image.fromarray(norm[y0:y1, x0:x1].astype(np.uint8)).save(out)
    return out


def page_html(cfg: dict, front: Path, back: Path) -> str:
    sw = cfg["spine_w"]
    fx, fy, fw, fh = cfg["front_box"]
    bx, by, bw, bh = cfg["back_box"]
    fonts = FONTS_DIR
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cormorant; src: url("{fonts}/CormorantGaramond[wght].ttf"); font-weight: 300 700; }}
@font-face {{ font-family: News; src: url("{fonts}/Newsreader[opsz,wght].ttf"); font-weight: 200 800; }}
@font-face {{ font-family: News; font-style: italic; src: url("{fonts}/Newsreader-Italic[opsz,wght].ttf"); font-weight: 200 800; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {2 * PANEL_W + sw + 2 * cfg["bleed"]}px; height: {PANEL_H + 2 * cfg["bleed"]}px;
  background: {cfg["paper"]}; color: {cfg["ink"]}; }}
.cover {{ display: flex; width: {2 * PANEL_W + sw}px; height: {PANEL_H}px; margin: {cfg["bleed"]}px; }}
.panel {{ position: relative; width: {PANEL_W}px; height: {PANEL_H}px; overflow: hidden; isolation: isolate;
  background-color: {cfg["paper"]}; }}
.art {{ position: absolute; z-index: 1; object-fit: contain; mix-blend-mode: multiply; }}
.spine {{ position: relative; width: {sw}px; height: {PANEL_H}px; background: {cfg["paper"]};
  border-left: 0.6px solid rgba(42,35,29,0.28); border-right: 0.6px solid rgba(42,35,29,0.28); }}
.spine div {{ position: absolute; left: 50%; writing-mode: vertical-rl; transform: translateX(-50%);
  font-family: Cormorant; font-weight: 500; white-space: nowrap; }}
.caps {{ text-transform: uppercase; }}
.rule {{ display: flex; align-items: center; justify-content: center; gap: 10px; }}
.rule span {{ display: block; width: 86px; height: 1.1px; background: {cfg["ink"]}; }}
.rule i {{ display: block; width: 7px; height: 7px; background: {cfg["ink"]}; transform: rotate(45deg); }}
.front .header {{ position: absolute; top: 24px; width: 100%; text-align: center; z-index: 2;
  font-family: Cormorant; font-weight: 600; font-size: 15px; letter-spacing: 0.36em; padding-left: 0.36em; }}
.front .title {{ position: absolute; top: 676px; width: 100%; text-align: center; z-index: 2;
  font-family: Cormorant; font-weight: 400; font-size: 76px; line-height: 1; letter-spacing: 0.16em; padding-left: 0.16em; }}
.front .rule {{ position: absolute; top: 774px; width: 100%; z-index: 2; }}
.front .subtitle {{ position: absolute; top: 800px; width: 100%; text-align: center; z-index: 2;
  font-family: News; font-style: italic; font-weight: 400; font-size: 24px; font-variation-settings: "opsz" 36; }}
.back .heading {{ position: absolute; top: 528px; width: 100%; text-align: center; z-index: 2;
  font-family: Cormorant; font-weight: 600; font-size: 19px; letter-spacing: 0.34em; padding-left: 0.34em; }}
.back .rule {{ position: absolute; top: 566px; width: 100%; z-index: 2; }}
.back .blurb {{ position: absolute; top: 594px; left: 120px; width: 360px; text-align: center; z-index: 2;
  font-family: News; font-weight: 400; font-size: 19.5px; line-height: 1.5; font-variation-settings: "opsz" 18;
  hyphens: none; text-wrap: balance; }}
</style></head><body><div class="cover">
<section class="panel back">
  <img class="art" src="{back}" style="left:{bx}px; top:{by}px; width:{bw}px; height:{bh}px">
  <div class="heading caps">{cfg["back_heading"]}</div>
  <div class="rule"><span></span><i></i><span></span></div>
  <p class="blurb">{cfg["blurb"]}</p>
</section>
<section class="spine">
  <div style="top:14px; font-size:16px">{cfg["spine_top"]}</div>
  <div class="caps" style="top:50%; transform:translate(-50%,-50%); font-size:21px; letter-spacing:0.42em">{cfg["title"]}</div>
  <div style="bottom:16px; font-size:15px; letter-spacing:0.08em">{cfg["spine_bottom"]}</div>
</section>
<section class="panel front">
  <img class="art" src="{front}" style="left:{fx}px; top:{fy}px; width:{fw}px; height:{fh}px">
  <div class="header caps">{cfg["header"]}</div>
  <div class="title caps">{cfg["title"]}</div>
  <div class="rule"><span></span><i></i><span></span></div>
  <div class="subtitle">{cfg["subtitle"]}</div>
</section>
</div></body></html>"""


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    design_path, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    cfg = DEFAULTS | json.loads(design_path.read_text())
    unknown = set(cfg) - set(DEFAULTS) - {"front_art", "back_art", "label", "note"}
    if unknown:
        sys.exit(f"{design_path}: unknown keys {sorted(unknown)}")
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        base = design_path.parent
        front = ink_layer(base / cfg["front_art"], tmpdir / "front.png")
        back = ink_layer(base / cfg["back_art"], tmpdir / "back.png")
        html = tmpdir / "cover.html"
        html.write_text(page_html(cfg, front, back))
        bleed = cfg["bleed"]
        if (2 * bleed) % 1:
            sys.exit(
                f"bleed {bleed} must be a multiple of 0.5 CSS px, so the window is whole"
            )
        width = round(2 * PANEL_W + cfg["spine_w"] + 2 * bleed)
        height = round(PANEL_H + 2 * bleed)
        subprocess.run(
            [
                find_chrome(),
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--hide-scrollbars",
                "--allow-file-access-from-files",
                f"--force-device-scale-factor={SCALE}",
                f"--window-size={width},{height}",
                "--virtual-time-budget=3000",
                f"--screenshot={out}",
                html.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    with Image.open(out) as img:
        print(f"{out}: {img.size[0]}x{img.size[1]} px")


if __name__ == "__main__":
    main()
