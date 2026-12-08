# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==13.0.0"]
# ///
"""Lay out a cover mood board as one tall JPEG: inspiration strips, then candidate covers, each
with the source images it was made from.

Usage: uv run moodboard.py <board.json> <out.jpg>

board.json (paths relative to the current directory; `examples/board.json` is a full one)::

    {
      "title": "Essay title",
      "subtitle": "One line on what the board is for",
      "strips": [{"label": "Covers that worked", "images": ["path", ...]}],
      "designs": [{
        "label": "Three masks",
        "image": "designs/three-masks.jpg",
        "note": "One line on the idea",
        "sources": ["generated/masks-1.png", "refs/board-item.webp", ...]
      }]
    }

Strips are rows of thumbnails (covers that worked, the inspiration board). Designs go two to a
row, each with a heading, the cover, a row of its sources (every generated panel and reference
it used) and a one-line note. A row of thumbnails shrinks to fit its width rather than dropping
an image. The same file drives `decal_board.py`, which lays the board out on an editable canvas.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH = 2400
MARGIN = 60
GAP = 16
STRIP_H = 230
SOURCE_H = 170
COVER_ASPECT = 880 / 1599
BACKGROUND = (247, 240, 228)
INK = (28, 30, 60)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ITALIC = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"


def opaque(path: str) -> Image.Image:
    """The image as RGB, with any transparency flattened onto the board's background, not black."""
    image = Image.open(path)
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        flat = Image.new("RGBA", image.size, (*BACKGROUND, 255))
        flat.alpha_composite(image)
        image = flat
    return image.convert("RGB")


def thumbnail_row(paths: list[str], width: int, max_height: int) -> Image.Image:
    """Images side by side at one height, the largest that fits `width` (capped at max_height)."""
    images = [opaque(p) for p in paths]
    if not images:
        return Image.new("RGB", (width, 1), BACKGROUND)
    aspect_sum = sum(im.width / im.height for im in images)
    height = min(max_height, int((width - GAP * (len(images) - 1)) / aspect_sum))
    row = Image.new("RGB", (width, height), BACKGROUND)
    x = 0
    for im in images:
        im = im.resize((round(im.width * height / im.height), height), Image.Resampling.LANCZOS)
        row.paste(im, (x, 0))
        x += im.width + GAP
    return row


def wrapped(text: str, font: ImageFont.FreeTypeFont, width: int) -> tuple[str, int]:
    """Text broken into lines that fit `width`, and the height those lines take."""
    lines: list[str] = []
    for word in text.split():
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and font.getlength(trial) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    line_h = round(font.size * 1.3)
    return "\n".join(lines), line_h * max(len(lines), 1)


def design_block(design: dict, width: int, fonts: dict) -> Image.Image:
    cover_h = round(width * COVER_ASPECT)
    sources = thumbnail_row(design.get("sources", []), width, SOURCE_H)
    label, label_h = wrapped(design["label"], fonts["heading"], width)
    note, note_h = wrapped(design["note"], fonts["note"], width)
    top = label_h + 10
    block = Image.new("RGB", (width, top + cover_h + 12 + SOURCE_H + 16 + note_h), BACKGROUND)
    draw = ImageDraw.Draw(block)
    draw.multiline_text((0, 0), label, font=fonts["heading"], fill=INK, spacing=8)
    cover = opaque(design["image"]).resize((width, cover_h))
    block.paste(cover, (0, top))
    block.paste(sources, (0, top + cover_h + 12))
    note_y = top + cover_h + 12 + SOURCE_H + 16
    draw.multiline_text((0, note_y), note, font=fonts["note"], fill=INK, spacing=6)
    return block


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    board = json.loads(Path(sys.argv[1]).read_text())
    fonts = {
        "title": ImageFont.truetype(BOLD, 56),
        "subtitle": ImageFont.truetype(ITALIC, 32),
        "heading": ImageFont.truetype(BOLD, 34),
        "note": ImageFont.truetype(ITALIC, 27),
    }
    col_w = (WIDTH - 3 * MARGIN) // 2
    strips = [thumbnail_row(s["images"], WIDTH - 2 * MARGIN, STRIP_H) for s in board["strips"]]
    blocks = [design_block(d, col_w, fonts) for d in board["designs"]]
    rows = [blocks[i : i + 2] for i in range(0, len(blocks), 2)]
    text_w = WIDTH - 2 * MARGIN
    title, title_h = wrapped(board["title"], fonts["title"], text_w)
    subtitle, subtitle_h = wrapped(board["subtitle"], fonts["subtitle"], text_w)
    labels = [wrapped(s["label"], fonts["heading"], text_w) for s in board["strips"]]
    header = MARGIN + title_h + 10 + subtitle_h + 40
    height = header + sum(s.height + h + 60 for s, (_, h) in zip(strips, labels, strict=True))
    height += sum(max(b.height for b in row) + 40 for row in rows) + MARGIN
    canvas = Image.new("RGB", (WIDTH, height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.multiline_text((MARGIN, MARGIN), title, font=fonts["title"], fill=INK, spacing=10)
    subtitle_y = MARGIN + title_h + 10
    draw.multiline_text((MARGIN, subtitle_y), subtitle, font=fonts["subtitle"], fill=INK)
    y = header
    for image, (label, label_h) in zip(strips, labels, strict=True):
        draw.multiline_text((MARGIN, y), label, font=fonts["heading"], fill=INK, spacing=8)
        canvas.paste(image, (MARGIN, y + label_h + 10))
        y += label_h + 10 + image.height + 50
    for row in rows:
        for i, block in enumerate(row):
            canvas.paste(block, (MARGIN + i * (col_w + MARGIN), y))
        y += max(b.height for b in row) + 40
    canvas.save(sys.argv[2], quality=88)
    print(sys.argv[2], canvas.size)


if __name__ == "__main__":
    main()
