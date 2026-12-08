# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.3.5", "pillow==12.0.0", "pikepdf==9.5.2"]
# ///
"""Build a print-ready wraparound book cover PDF via Typst (`inkhaven-book/cover.typ`).

Usage:
    uv run inkhaven-book/tools/build_cover_pdf.py <design.json> <out.pdf> [options]

Examples:
    # Press-ready PDF with 0.125 in bleed and /TrimBox + /BleedBox metadata:
    uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful.pdf

    # Compute spine width from exact interior page count + paper stock:
    uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful-240p.pdf \\
        --pages 240 --stock kdp-cream

    # Proof PDF + PNG preview showing trim, spine-fold, and safe-zone overlays:
    uv run inkhaven-book/tools/build_cover_pdf.py inkhaven-book/print/faithful.json inkhaven-book/out/faithful-proof.pdf \\
        --guides --png inkhaven-book/out/faithful-proof.png

Why Typst instead of a Chromium PNG screenshot:
    - All typography and rules stay crisp vector paths with embedded Cormorant Garamond
      and Newsreader font subsets (rendered at full 1200-2400 dpi printer RIP resolution).
    - Exact physical dimensions in inches with /TrimBox and /BleedBox PDF page boxes.
    - Each engraving is paper-normalised and pre-multiplied onto the exact flat cream
      ground (zero transparency, zero rectangle seam, PDF/X-1a friendly).
"""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pikepdf
from PIL import Image

TOOLS = Path(__file__).resolve().parent
BOOK_DIR = TOOLS.parent
REPO_ROOT = BOOK_DIR.parent
COVER_TYP = BOOK_DIR / "cover.typ"
FONTS_DIR = BOOK_DIR / "fonts"

PAPER_WHITE_POINT = 0.93
EDGE_FADE = 60  # source px

# Caliper in inches per interior page for standard POD paper stocks.
PAPER_CALIPERS: dict[str, float] = {
    "kdp-cream": 0.0025,
    "kdp-white": 0.002252,
    "ingram-cream": 0.00225,
    "ingram-white-50": 0.002252,
    "ingram-white-70": 0.002347,
}

DEFAULTS = {
    "spine_w": 45,  # CSS px (100 px = 1 in -> 0.45 in)
    "bleed": 12.5,  # CSS px (12.5 -> 0.125 in KDP / IngramSpark / Mixam standard)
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
    "front_box": [20, 40, 560, 640],
    "back_box": [130, 30, 340, 470],
}


def hex_to_rgb(hex_color: str) -> np.ndarray:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex colour, got {hex_color!r}")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def fade_edges(img: np.ndarray) -> np.ndarray:
    """Fade the outer EDGE_FADE px towards white so no paper rectangle appears."""
    h, w = img.shape[:2]
    ys = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    xs = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    weight = np.clip(np.minimum(ys, xs) / EDGE_FADE, 0, 1)[..., None]
    return 255.0 - (255.0 - img) * weight


def prep_art_on_paper(
    src: Path, out: Path, paper_hex: str, *, transparent: bool = False
) -> tuple[int, int]:
    """Normalise an engraving's paper to white and crop to ink.

    When ``transparent=False`` (default, RGB press workflow), the normalised ink is
    multiplied directly onto ``paper_hex`` as an opaque RGB PNG whose outer border matches
    the page fill identically (zero transparency, zero seam, safe when the whole PDF is
    later converted to CMYK with one ICC profile).

    When ``transparent=True`` (used for ``--color-mode cmyk``), paper luminance becomes
    alpha transparency so the vector CMYK paper fill shows through with zero box mismatch.
    """
    img = np.asarray(Image.open(src).convert("RGB"), dtype=np.float32)
    corners = np.concatenate(
        [img[:40, :40], img[:40, -40:], img[-40:, :40], img[-40:, -40:]]
    )
    paper_est = np.median(corners.reshape(-1, 3), axis=0)
    norm = np.clip(img / paper_est * 255.0 / PAPER_WHITE_POINT, 0, 255)
    norm = fade_edges(norm)

    dark = norm.min(axis=2) < 225
    ys, xs = np.nonzero(dark)
    if len(ys) == 0:
        raise ValueError(f"{src}: no ink found against paper {paper_est}")
    pad = 12
    y0, y1 = max(int(ys.min()) - pad, 0), min(int(ys.max()) + pad, img.shape[0])
    x0, x1 = max(int(xs.min()) - pad, 0), min(int(xs.max()) + pad, img.shape[1])
    cropped = norm[y0:y1, x0:x1]

    if transparent:
        # Unmix ink over white: white (255) -> alpha 0; darkest channel sets opacity.
        alpha = np.clip(1.0 - cropped.min(axis=2) / 255.0, 0.0, 1.0)
        safe_a = np.where(alpha > 1e-4, alpha, 1.0)[..., None]
        rgb = np.clip(255.0 - (255.0 - cropped) / safe_a, 0, 255)
        rgba = np.dstack([rgb, alpha * 255.0]).round().astype(np.uint8)
        Image.fromarray(rgba, mode="RGBA").save(out)
        return rgba.shape[1], rgba.shape[0]

    # Multiply onto the exact target cream ground (mathematically identical to CSS multiply).
    target = hex_to_rgb(paper_hex)
    blended = np.clip(cropped * (target / 255.0), 0, 255).round().astype(np.uint8)
    Image.fromarray(blended).save(out)
    return blended.shape[1], blended.shape[0]


def effective_dpi(px_w: int, px_h: int, box_w_in: float, box_h_in: float) -> float:
    """Compute effective print DPI when an image is fitted with `contain` inside a box."""
    scale = min(box_w_in / px_w, box_h_in / px_h)
    return 1.0 / scale


def find_typst() -> str:
    for candidate in (
        os.environ.get("TYPST"),
        shutil.which("typst"),
        str(Path.home() / ".local/bin/typst"),
    ):
        if candidate and Path(candidate).exists():
            return candidate
    raise FileNotFoundError(
        "typst CLI not found. Install from https://github.com/typst/typst/releases or set TYPST."
    )


def stamp_pdf_boxes(pdf_path: Path, bleed_in: float) -> tuple[float, float]:
    """Write exact /TrimBox and /BleedBox into the single-page cover PDF."""
    bleed_pt = bleed_in * 72.0
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        page = pdf.pages[0]
        mb = [float(v) for v in page.MediaBox]
        x0, y0, x1, y1 = mb
        page.BleedBox = pikepdf.Array([x0, y0, x1, y1])
        page.TrimBox = pikepdf.Array(
            [x0 + bleed_pt, y0 + bleed_pt, x1 - bleed_pt, y1 - bleed_pt]
        )
        pdf.save(pdf_path)
        return (x1 - x0) / 72.0, (y1 - y0) / 72.0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compile a print-ready wraparound book cover PDF with Typst."
    )
    parser.add_argument("design", type=Path, help="Design JSON (e.g. inkhaven-book/print/faithful.json)")
    parser.add_argument("out", type=Path, help="Output PDF path")
    parser.add_argument("--trim-w", type=float, default=6.0, help="Trim width in inches (default: 6.0)")
    parser.add_argument("--trim-h", type=float, default=9.0, help="Trim height in inches (default: 9.0)")
    parser.add_argument("--spine-in", type=float, default=None, help="Override spine width in inches")
    parser.add_argument("--pages", type=int, default=None, help="Interior page count (computes spine width with --stock)")
    parser.add_argument(
        "--stock",
        choices=sorted(PAPER_CALIPERS),
        default="kdp-cream",
        help="Paper stock caliper for --pages (default: kdp-cream)",
    )
    parser.add_argument(
        "--bleed-in",
        type=float,
        default=None,
        help="Override outer bleed in inches (default: design's bleed, or 0.125 in)",
    )
    parser.add_argument(
        "--color-mode",
        choices=("rgb", "cmyk"),
        default="rgb",
        help="Vector colour space for Typst paper/ink (default: rgb)",
    )
    parser.add_argument(
        "--guides",
        action="store_true",
        help="Overlay proof guides (trim box, spine fold lines, safe zones). Never use for press!",
    )
    parser.add_argument(
        "--png",
        type=Path,
        default=None,
        help="Also render a PNG preview via Typst at --ppi",
    )
    parser.add_argument("--ppi", type=int, default=150, help="PPI for --png preview (default: 150)")
    args = parser.parse_args()

    design_path = args.design.resolve()
    out_path = args.out.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    raw_cfg = json.loads(design_path.read_text())
    cfg = DEFAULTS | raw_cfg
    unknown = set(cfg) - set(DEFAULTS) - {"front_art", "back_art", "label", "note"}
    if unknown:
        raise SystemExit(f"{design_path}: unknown keys {sorted(unknown)}")

    if args.spine_in is not None and args.pages is not None:
        raise SystemExit("Pass either --spine-in or --pages, not both.")
    if args.pages is not None:
        spine_w_in = round(args.pages * PAPER_CALIPERS[args.stock], 4)
    elif args.spine_in is not None:
        spine_w_in = args.spine_in
    else:
        spine_w_in = cfg["spine_w"] / 100.0

    bleed_in = args.bleed_in if args.bleed_in is not None else (cfg["bleed"] / 100.0)
    front_box_in = [v / 100.0 for v in cfg["front_box"]]
    back_box_in = [v / 100.0 for v in cfg["back_box"]]

    base = design_path.parent
    front_src = (base / cfg["front_art"]).resolve()
    back_src = (base / cfg["back_art"]).resolve()
    for p in (front_src, back_src):
        if not p.exists():
            raise SystemExit(f"Missing artwork: {p}")

    typst = find_typst()

    # Typst resolves paths relative to --root (here REPO_ROOT), so place prepared
    # art inside a temp dir under inkhaven-book/build/ and clean it up automatically.
    build_root = BOOK_DIR / "build"
    build_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build_root, prefix="cover-") as tmp:
        tmpdir = Path(tmp)
        front_prep = tmpdir / "front.png"
        back_prep = tmpdir / "back.png"
        transparent = args.color_mode == "cmyk"
        fw_px, fh_px = prep_art_on_paper(
            front_src, front_prep, cfg["paper"], transparent=transparent
        )
        bw_px, bh_px = prep_art_on_paper(
            back_src, back_prep, cfg["paper"], transparent=transparent
        )

        front_dpi = effective_dpi(fw_px, fh_px, front_box_in[2], front_box_in[3])
        back_dpi = effective_dpi(bw_px, bh_px, back_box_in[2], back_box_in[3])

        payload = {
            "front_art": "/" + front_prep.relative_to(REPO_ROOT).as_posix(),
            "back_art": "/" + back_prep.relative_to(REPO_ROOT).as_posix(),
            "trim_w_in": args.trim_w,
            "trim_h_in": args.trim_h,
            "spine_w_in": spine_w_in,
            "bleed_in": bleed_in,
            "paper": cfg["paper"],
            "ink": cfg["ink"],
            "color_mode": args.color_mode,
            "header": cfg["header"],
            "title": cfg["title"],
            "subtitle": cfg["subtitle"],
            "back_heading": cfg["back_heading"],
            "blurb": cfg["blurb"],
            "spine_top": cfg["spine_top"],
            "spine_bottom": cfg["spine_bottom"],
            "front_box_in": front_box_in,
            "back_box_in": back_box_in,
            "guides": args.guides,
        }

        common_cmd = [
            typst,
            "compile",
            "--root",
            str(REPO_ROOT),
            "--font-path",
            str(FONTS_DIR),
            "--input",
            f"cfg={json.dumps(payload)}",
            str(COVER_TYP),
        ]
        subprocess.run([*common_cmd, str(out_path)], check=True)

        if args.png is not None:
            png_path = args.png.resolve()
            png_path.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [*common_cmd, "--format", "png", "--ppi", str(args.ppi), str(png_path)],
                check=True,
            )

    full_w_in, full_h_in = stamp_pdf_boxes(out_path, bleed_in)
    print(f"Wrote {out_path}")
    print(
        f"  PDF MediaBox/BleedBox: {full_w_in:.4f} x {full_h_in:.4f} in "
        f"(Trim: {2 * args.trim_w + spine_w_in:.4f} x {args.trim_h:.4f} in, "
        f"Spine: {spine_w_in:.4f} in, Bleed: {bleed_in:.4f} in)"
    )
    print(
        f"  Artwork effective DPI: front={front_dpi:.0f} dpi ({fw_px}x{fh_px} px), "
        f"back={back_dpi:.0f} dpi ({bw_px}x{bh_px} px)"
    )
    if min(front_dpi, back_dpi) < 300:
        print(
            "  WARNING: artwork is below 300 dpi (1K draft?). Upscale with inkhaven-book/tools/upscale.py "
            "or pick a design under inkhaven-book/print/ for press."
        )
    if args.guides:
        print("  NOTE: proof guides are enabled — re-run without --guides for the press file.")


if __name__ == "__main__":
    main()
