# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==13.0.0"]
# ///
"""Fit one image (a single generated scene, a painting, a code-drawn picture) to the cover size.

Usage: uv run fit_cover.py <in> <out.jpg> [--focus 0.5,0.5]

Scales the image to cover 1599x880 and crops the rest. --focus sets where the crop sits, as
x,y from 0 to 1 (0,0 keeps the top-left; 0.5,0.5 is centred). Use it for covers that are one
picture in three parts (three objects on one ledge, a scene with three figures) rather than
three panels, which go through triptych.py.
"""

import argparse

from PIL import Image

WIDTH, HEIGHT = 1599, 880


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("image")
    parser.add_argument("out")
    parser.add_argument("--focus", default="0.5,0.5", help="crop position x,y from 0 to 1")
    args = parser.parse_args()
    fx, fy = (float(v) for v in args.focus.split(","))
    if not (0 <= fx <= 1 and 0 <= fy <= 1):
        raise SystemExit(f"--focus wants x,y from 0 to 1, got {args.focus!r}")
    image = Image.open(args.image).convert("RGB")
    scale = max(WIDTH / image.width, HEIGHT / image.height)
    size = (round(image.width * scale), round(image.height * scale))
    image = image.resize(size, Image.Resampling.LANCZOS)
    left, top = round((size[0] - WIDTH) * fx), round((size[1] - HEIGHT) * fy)
    image.crop((left, top, left + WIDTH, top + HEIGHT)).save(args.out, quality=90)
    print(args.out)


if __name__ == "__main__":
    main()
