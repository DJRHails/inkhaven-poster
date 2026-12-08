# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==13.0.0"]
# ///
"""Lay three panel images side by side as one cover (three 533x880 panels, 1599x880 in all),
and lay cut-out subjects over the top so they can reach across the seams.

Usage:
    uv run triptych.py <out.jpg> <left> <middle> <right>
        [--focus 0.5,0.5,0.5] [--overlay cut.png@p3,-110,0 ...] [--overlay cut.png@x,y,width]

Each panel is scaled to the cover's height and cropped to a third of its width. `--focus` sets
where each crop sits, from 0 (the panel's left edge) to 1 (its right edge); 0.5 is centred.
Move it off centre when a subject sits near an edge.

`--overlay` lays a transparent-background PNG over the finished cover, so a subject can reach
across a seam (an octopus's legs into the next panel), which reads better than three sealed
boxes. Use the in-register form, `cut.png@pN,dx,dy`: a cut-out the size of panel N's source
(cutout.py keeps that size) gets exactly that panel's scale and position, so it matches the other
panels' subjects, then moves by dx, dy. Never rescale a subject by eye; a jar sized by guesswork
came out bigger than its neighbours. `cut.png@x,y[,width]` places a cut-out at cover pixel (x,
y) for anything not cut from a panel. Repeat --overlay for several; later ones go on top. Give
the subject's own panel a plain ground (or paint the subject out) so it doesn't appear twice.
"""

import argparse
from pathlib import Path

from PIL import Image

WIDTH, HEIGHT = 1599, 880
PANEL = WIDTH // 3


def placement(size: tuple[int, int], focus: float) -> tuple[float, int, int]:
    """Scale and crop offset (left, top) that fit an image of `size` into one panel."""
    scale = max(HEIGHT / size[1], PANEL / size[0])
    left = round((round(size[0] * scale) - PANEL) * focus)
    top = (round(size[1] * scale) - HEIGHT) // 2
    return scale, left, top


def fill(path: Path, focus: float) -> Image.Image:
    image = Image.open(path).convert("RGB")
    scale, left, top = placement(image.size, focus)
    size = (round(image.width * scale), round(image.height * scale))
    image = image.resize(size, Image.Resampling.LANCZOS)
    return image.crop((left, top, left + PANEL, top + HEIGHT))


def overlay(cover: Image.Image, spec: str, focus: list[float]) -> None:
    """Paste a transparent-background PNG over the cover.

    `path@pN[,dx,dy]` lays it in register with panel N (1-3): the same scale and position that
    panel's image got, so a cut-out of that panel matches the other panels' sizes, nudged by
    dx, dy. `path@x,y[,width]` places it at cover pixel (x, y), scaled to `width` if given.
    """
    path, _, where = spec.rpartition("@")
    subject = Image.open(path).convert("RGBA") if path else None
    if subject is None:
        raise SystemExit(f"--overlay wants path@pN[,dx,dy] or path@x,y[,width], got {spec!r}")
    if subject.getchannel("A").getextrema()[0] == 255:
        raise SystemExit(f"{path} has no transparent pixels: cut the subject out first")
    if where.startswith("p"):
        panel, *nudge = (int(v) for v in where[1:].split(","))
        dx, dy = nudge if nudge else (0, 0)
        scale, left, top = placement(subject.size, focus[panel - 1])
        size = (round(subject.width * scale), round(subject.height * scale))
        subject = subject.resize(size, Image.Resampling.LANCZOS)
        cover.alpha_composite(subject, ((panel - 1) * PANEL - left + dx, -top + dy))
        return
    numbers = [int(v) for v in where.split(",")]
    if len(numbers) == 3:
        width = numbers[2]
        height = round(subject.height * width / subject.width)
        subject = subject.resize((width, height), Image.Resampling.LANCZOS)
    cover.alpha_composite(subject, (numbers[0], numbers[1]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("panels", type=Path, nargs=3)
    parser.add_argument("--focus", default="0.5,0.5,0.5", help="crop position per panel, 0-1")
    parser.add_argument(
        "--overlay", action="append", default=[], help="path@pN[,dx,dy] or path@x,y[,width]"
    )
    args = parser.parse_args()
    focus = [float(v) for v in args.focus.split(",")]
    if len(focus) != 3 or not all(0 <= f <= 1 for f in focus):
        raise SystemExit(f"--focus wants three numbers from 0 to 1, got {args.focus!r}")
    cover = Image.new("RGBA", (WIDTH, HEIGHT))
    for i, (panel, f) in enumerate(zip(args.panels, focus, strict=True)):
        cover.paste(fill(panel, f).convert("RGBA"), (i * PANEL, 0))
    for spec in args.overlay:
        overlay(cover, spec, focus)
    cover.convert("RGB").save(args.out, quality=90)
    print(args.out)


if __name__ == "__main__":
    main()
