# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0"]
# ///
"""Code-made treatments over three cover panels: redaction bars and reeded glass.

Usage:
    uv run treatments.py bars <out.jpg> <left> <middle> <right> --eye-top 219 --eye-bottom 320
        [--bar-width 376] [--swing 62] [--hinge-x 148]
    uv run treatments.py reeds <out.jpg> <portrait>

``bars`` lays out three portraits, puts a black bar across each pair of eyes (centred on its
panel, never crossing a seam), and hinges the third bar at its top-left corner and swings it down
by ``--swing`` degrees. ``--hinge-x`` moves that corner (panel pixels) to something in the
picture, such as the edge of the sitter's hair. The swung bar is drawn on the whole cover, so it
may cross into the middle panel. Read the eye line off a grid of the cropped panels first.

``reeds`` shows one portrait three times: behind heavy reeded glass, light reeded glass, then
clear. A famous face (a well-known painting) reads best: it stays recognisable through the reeds.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 1599, 880
PANEL = WIDTH // 3
BLACK = (12, 12, 14, 255)
HEAVY_REEDS = (26, -2.6)  # flute width in px, magnification (negative flips each flute)
LIGHT_REEDS = (44, -1.4)


def fill(path: Path) -> Image.Image:
    """Scale a panel image to the cover height and centre-crop it to one panel's width."""
    image = Image.open(path).convert("RGB")
    scale = max(HEIGHT / image.height, PANEL / image.width)
    size = (round(image.width * scale), round(image.height * scale))
    image = image.resize(size, Image.Resampling.LANCZOS)
    left, top = (image.width - PANEL) // 2, (image.height - HEIGHT) // 2
    return image.crop((left, top, left + PANEL, top + HEIGHT))


def cover_of(panels: list[Image.Image]) -> Image.Image:
    cover = Image.new("RGBA", (WIDTH, HEIGHT))
    for i, panel in enumerate(panels):
        cover.paste(panel.convert("RGBA"), (i * PANEL, 0))
    return cover


def redaction_bars(
    panels: list[Path], eye: tuple[int, int], bar_width: int, swing: float, hinge_x: int | None
) -> Image.Image:
    """Black bars over the eyes of three portraits; the third bar hinged and swung down."""
    cover = cover_of([fill(p) for p in panels])
    top, bottom = eye
    for i in range(3):
        left = i * PANEL + (PANEL - bar_width) // 2
        box = (left, top, left + bar_width, bottom)
        layer = Image.new("RGBA", cover.size, (0, 0, 0, 0))
        if i == 2 and hinge_x is not None:
            box = (i * PANEL + hinge_x, top, box[2], bottom)
        ImageDraw.Draw(layer).rectangle(box, fill=BLACK)
        if i == 2:
            hinge = (box[0], box[1])
            layer = layer.rotate(-swing, resample=Image.Resampling.BICUBIC, center=hinge)
        cover.alpha_composite(layer)
    return cover.convert("RGB")


def reeded(panel: Image.Image, flute: int, magnify: float) -> Image.Image:
    """Vertical reeded glass: each flute shows a flipped, squeezed strip of what lies behind."""
    src = np.asarray(panel).astype(np.float32)
    x = np.arange(src.shape[1])
    centre = (x // flute) * flute + flute / 2
    sample = np.clip(np.round(centre + (x - centre) * magnify), 0, src.shape[1] - 1).astype(int)
    shade = 0.88 + 0.18 * np.cos((x - centre) / (flute / 2) * np.pi / 2) ** 2
    out = src[:, sample, :] * shade[None, :, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def reeded_glass(portrait: Path) -> Image.Image:
    face = fill(portrait)
    panels = [reeded(face, *HEAVY_REEDS), reeded(face, *LIGHT_REEDS), face]
    return cover_of(panels).convert("RGB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="treatment", required=True)
    bars = sub.add_parser("bars", help="redaction bars over three portraits")
    bars.add_argument("out", type=Path)
    bars.add_argument("panels", type=Path, nargs=3)
    bars.add_argument("--eye-top", type=int, required=True, help="panel px of the bar's top")
    bars.add_argument("--eye-bottom", type=int, required=True, help="panel px of its bottom")
    bars.add_argument("--bar-width", type=int, default=376)
    bars.add_argument("--swing", type=float, default=62, help="degrees the third bar swings")
    bars.add_argument("--hinge-x", type=int, help="panel px of the third bar's hinge corner")
    reeds = sub.add_parser("reeds", help="one portrait behind heavy, light and no reeded glass")
    reeds.add_argument("out", type=Path)
    reeds.add_argument("portrait", type=Path)
    args = parser.parse_args()
    if args.treatment == "bars":
        eye = (args.eye_top, args.eye_bottom)
        cover = redaction_bars(args.panels, eye, args.bar_width, args.swing, args.hinge_x)
    else:
        cover = reeded_glass(args.portrait)
    cover.save(args.out, quality=90)
    print(args.out)


if __name__ == "__main__":
    main()
