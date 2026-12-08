# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==12.0.0"]
# ///
"""Tile finished wraparounds two to a row, each labelled. Usage: board.py out.jpg a.png b.png …"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCALE, GAP, LABEL_H = 0.25, 24, 44
FONT = Path(__file__).resolve().parent.parent / "fonts" / "CormorantGaramond[wght].ttf"


def main() -> None:
    out, paths = sys.argv[1], sys.argv[2:]
    ims = [Image.open(p).convert("RGB") for p in paths]
    tw, th = int(ims[0].width * SCALE), int(ims[0].height * SCALE)
    cols = 2 if len(ims) > 1 else 1
    rows = -(-len(ims) // cols)
    sheet = Image.new(
        "RGB", (cols * (tw + GAP) + GAP, rows * (th + GAP + LABEL_H) + GAP), "#3a3632"
    )
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(FONT), 32)
    for i, (path, im) in enumerate(zip(paths, ims)):
        x = GAP + (i % cols) * (tw + GAP)
        y = GAP + (i // cols) * (th + GAP + LABEL_H)
        draw.text(
            (x, y), Path(path).stem.replace("-", " ").title(), fill="#f2ead8", font=font
        )
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + LABEL_H))
    sheet.save(out, quality=88)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
