# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==13.0.0"]
# ///
"""Tile images into one contact sheet, each labelled with its file name.

Usage: uv run contact_sheet.py <out.jpg> <image> ... [--cols 6] [--width 300]

Use it to choose references from samelens_search.sh's thumbnails, or to set a new board beside
recent covers before sharing it. Each tile is cover-shaped (1599x880) with the image fitted
inside it and the last two parts of its path written underneath.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

LABEL_HEIGHT = 18


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("out")
    parser.add_argument("images", nargs="+")
    parser.add_argument("--cols", type=int, default=6)
    parser.add_argument("--width", type=int, default=300)
    args = parser.parse_args()
    tile_w = args.width
    tile_h = round(tile_w * 880 / 1599) + LABEL_HEIGHT
    rows = -(-len(args.images) // args.cols)
    sheet = Image.new("RGB", (tile_w * args.cols, tile_h * rows), "white")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(args.images):
        img = Image.open(path).convert("RGB")
        img.thumbnail((tile_w, tile_h - LABEL_HEIGHT))
        x, y = (i % args.cols) * tile_w, (i // args.cols) * tile_h
        sheet.paste(img, (x, y))
        draw.text(
            (x + 4, y + tile_h - LABEL_HEIGHT + 2),
            "/".join(Path(path).parts[-2:]),
            "black",
        )
    sheet.save(args.out, quality=88)
    print(args.out)


if __name__ == "__main__":
    main()
