# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0"]
# ///
"""Cut a subject off a flat ground by colour key, for laying it across seams or onto a new ground.

Usage: uv run cutout.py <in.png> <out.png> [--tolerance 38] [--ground r,g,b] [--per-row]
    [--close 7] [--fill-holes] [--polygon x,y x,y ...] [--crop]

The ground colour is the median of the four corners unless --ground gives it. Pixels within
--tolerance of it (RGB distance) go transparent, with a soft edge. The cut-out keeps its source's
size, so `triptych.py --overlay out.png@p3` lays it back in register with that panel (same scale
as the other panels); --crop trims it to the subject instead.

A key reaches ground enclosed by the subject too (between an octopus's legs), which a flood fill
from the corners misses; glass and other tinted see-through parts stay partly transparent.

- A ground that shades from top to bottom (most generated grounds): --per-row estimates the
  ground for each row from its left and right margins.
- Glossy objects lose highlights as holes, and a white beard on pale paper keys out with the
  paper: --fill-holes makes every transparent region that doesn't reach the image border opaque
  again, so only ground connected to the border goes. It also fills ground enclosed by the
  subject, so don't use it on a subject with real gaps.
- A tinted rim of ground left round the subject: raise --tolerance (70 removed one). A subject
  losing parts close to the ground's colour: lower it.
- Check that the subject doesn't touch the image edge: a cut-out with a straight edge shows
  that cut once moved across a seam. Regenerate with a margin beyond the subject's tips.
- Holes that reach the image border (stained steel on a museum grey) escape --fill-holes:
  --close N first seals gaps up to about N pixels wide (a morphological closing).
- A subject on a busy, non-flat ground (a bus in a street, a figure in a scene): no colour key
  separates it. Trace it with --polygon in the image's own pixels (read them off a grid); the
  mask is then the polygon, feathered, and the key options are ignored.
- A painting on a dark, uneven ground: use decal's `image.cut-out-subject` instead.

Grounds this key can't separate, and what worked:
- White on cream (feathers on paper) and silver on grey with a shadow: a local-texture key
  (texture variance) plus a convex-hull mask.
- A grey-teal poster ground: a blue/green ratio key.
- Museum object photographs with a cast shadow and lit sweep: OpenCV GrabCut.
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

CORNER = 20  # px square sampled at each corner for the ground colour
MARGIN = 12  # px at each side of a row sampled for --per-row


def ground_of(rgb: np.ndarray, given: str | None, per_row: bool) -> np.ndarray:
    """The ground colour: one RGB triple, or one per row (shape rows x 1 x 3) with --per-row."""
    if given:
        return np.array([float(v) for v in given.split(",")])
    if per_row:
        sides = np.concatenate([rgb[:, :MARGIN], rgb[:, -MARGIN:]], axis=1)
        return np.median(sides, axis=1, keepdims=True)
    c = CORNER
    corners = [rgb[:c, :c], rgb[:c, -c:], rgb[-c:, :c], rgb[-c:, -c:]]
    return np.median(np.concatenate(corners).reshape(-1, 3), axis=0)


def fill_holes(mask: Image.Image) -> Image.Image:
    """Make opaque every transparent region not connected to the image border."""
    marked = mask.point(lambda a: 255 if a > 20 else 0).convert("L")
    w, h = marked.size
    # A transparent frame joins every region that touches the border, so one fill reaches them all.
    framed = ImageOps.expand(marked, border=1, fill=0)
    ImageDraw.floodfill(framed, (0, 0), 128)
    holes = framed.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 0 else 0)
    return Image.fromarray(np.maximum(np.asarray(mask), np.asarray(holes)))


def polygon_mask(size: tuple[int, int], points: list[str]) -> Image.Image:
    """A feathered mask filled inside a hand-traced polygon given in image pixels."""
    vertices = []
    for point in points:
        x, y = point.split(",")
        vertices.append((float(x), float(y)))
    if len(vertices) < 3:
        raise SystemExit(f"--polygon needs at least three x,y points, got {len(vertices)}")
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(vertices, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(1.2))


def key_mask(rgb: np.ndarray, args: argparse.Namespace) -> tuple[Image.Image, np.ndarray]:
    """The colour-key mask and the ground colour(s) it keyed against."""
    ground = ground_of(rgb, args.ground, args.per_row)
    distance = np.linalg.norm(rgb - ground, axis=2)
    alpha = np.clip((distance - args.tolerance) / (args.tolerance * 0.6), 0, 1) * 255
    mask = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    if args.close:
        size = args.close | 1  # MaxFilter/MinFilter need an odd size
        mask = mask.filter(ImageFilter.MaxFilter(size)).filter(ImageFilter.MinFilter(size))
    if args.fill_holes:
        mask = fill_holes(mask)
    return mask, ground


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("image")
    parser.add_argument("out")
    parser.add_argument("--tolerance", type=float, default=38)
    parser.add_argument("--ground", help="r,g,b; defaults to the corners' median")
    parser.add_argument("--per-row", action="store_true", help="ground estimated per row")
    parser.add_argument("--close", type=int, default=0, help="seal gaps up to N px first")
    parser.add_argument("--fill-holes", action="store_true", help="fill enclosed holes")
    parser.add_argument("--polygon", nargs="+", help="trace the subject: x,y x,y ... (pixels)")
    parser.add_argument("--crop", action="store_true", help="trim to the subject")
    args = parser.parse_args()
    rgb = np.asarray(Image.open(args.image).convert("RGB")).astype(np.float32)
    if args.polygon:
        mask, note = polygon_mask((rgb.shape[1], rgb.shape[0]), args.polygon), "polygon"
    else:
        mask, ground = key_mask(rgb, args)
        note = f"ground {np.asarray(ground).reshape(-1, 3).mean(axis=0).round().tolist()}"
    box = mask.point(lambda a: 255 if a > 20 else 0).getbbox()
    if box is None:
        raise SystemExit("everything matched the ground: lower --tolerance")
    cut = Image.fromarray(rgb.astype(np.uint8)).convert("RGBA")
    cut.putalpha(mask)
    (cut.crop(box) if args.crop else cut).save(args.out)
    print(args.out, note)


if __name__ == "__main__":
    main()
