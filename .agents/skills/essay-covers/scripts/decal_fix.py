# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0"]
# ///
"""Paint out a small flaw in one image with decal.sh's on-device inpainting.

Usage: uv run decal_fix.py <in.png> <out.png> --stroke 205,400 200,440 195,480 [--radius 30]
    [--pad 80]

The stroke is a brush path in the image's own pixel coordinates (read them off a grid of the
image); decal fills everything within --radius pixels of it from the surrounding picture. Use it
for small infills: a stray finger, a ribbon end, a seam, a smudge, the edge of an inset panel.
It is not for large areas or a whole background: recolour those in code or regenerate the panel.
A tiny speck can come back as a grey ghost; copy a clean patch over it in code instead.

A stroke within about twice its radius of an edge makes the patch spill past the image. Pass
--pad (pixels, at least twice the radius): the image is padded by repeating its edge pixels,
fixed, then cropped back. The script refuses to save if the stroke area comes back as solid
brush red (decal's mask instead of a result) or at the wrong size.

Needs the `decal` CLI (`curl -fsSL https://decal.sh/install.sh | sh`). The first run downloads
the inpainting model, and without a GPU each fix takes about a minute.
"""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SESSION = "decal-fix"
MASK_RED = 0.3  # refuse if this much more of the stroke area is pure red than in the original
ROUNDING = 2  # px a merged patch's bounds can overshoot by rounding (1 px seen); cropped away


def decal(*args: str) -> dict:
    out = subprocess.run(
        ["decal", *args],
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "DECAL_SESSION": SESSION},
    )
    if out.returncode != 0:
        raise RuntimeError(f"decal {args[0]} failed: {out.stderr.strip()[-500:]}")
    text = out.stdout.strip()
    return json.loads(text) if text.startswith("{") else {}


def pure_red(pixels: np.ndarray) -> float:
    """The fraction of pixels that are saturated red, like decal's brush mask."""
    r, g, b = pixels[..., 0], pixels[..., 1], pixels[..., 2]
    return float(((r > 180) & (g < 80) & (b < 80)).mean())


def stroke_area(
    points: list[tuple[float, float]], radius: float, size: tuple[int, int]
) -> np.ndarray:
    """A boolean mask of the pixels within `radius` of the stroke path (not its bounding box)."""
    area = Image.new("L", size, 0)
    draw = ImageDraw.Draw(area)
    if len(points) > 1:
        draw.line(points, fill=255, width=round(2 * radius))
    for x, y in points:
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)
    return np.asarray(area) > 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("image")
    parser.add_argument("out")
    parser.add_argument("--stroke", nargs="+", required=True, help="pixel points x,y ...")
    parser.add_argument("--radius", type=float, default=30, help="brush radius in pixels")
    parser.add_argument("--pad", type=int, default=0, help="edge padding in pixels, for edge fixes")
    args = parser.parse_args()
    scratch = Path(tempfile.mkdtemp(prefix="decal-fix-"))
    exported = scratch / "export.png"
    original = Image.open(args.image).convert("RGB")
    source = scratch / "padded.png"
    padded = np.pad(
        np.asarray(original), ((args.pad, args.pad), (args.pad, args.pad), (0, 0)), "edge"
    )
    Image.fromarray(padded).save(source)
    stroke_points: list[tuple[float, float]] = []
    for point in args.stroke:
        x, y = point.split(",")
        stroke_points.append((float(x), float(y)))
    decal("open", "--name", "essay-covers")
    try:
        record_id = decal("insert.image", "--data", f"@{source}", "--x", "0", "--y", "0")["id"]
        # Import scales the image to the view; pin it at 1:1 from the origin so world units are
        # the image's pixels, the stroke needs no mapping and the export keeps full resolution.
        one_to_one = {"transform": {"x": 0, "y": 0, "scaleX": 1, "scaleY": 1, "rotation": 0}}
        decal("records.update", "--id", record_id, "--patch", json.dumps(one_to_one))
        points = []
        for px, py in stroke_points:
            points += [px + args.pad, py + args.pad, 1.0]
        decal("select.set", "--ids", record_id)
        stroke = ",".join(f"{v:g}" for v in points)
        patch_id = decal("image.inpaint", f"--points={stroke}", f"--radius={args.radius:g}")[
            "patch"
        ]
        decal("result.keep")
        # The kept result is a separate patch layer over the image: merge the two into one
        # layer, then export just that layer, which is the image's own size at 1:1.
        decal("select.set", "--ids", f"{record_id},{patch_id}")
        decal("selection.merge")
        decal("export.png", "--scope", "selection", "--out", str(exported))
    finally:
        decal("close")
    # Check the export in scratch before writing `out`, so a bad export never replaces it
    # (or the original, when fixing in place).
    with Image.open(exported) as fixed:
        fixed = fixed.convert("RGB")
    expected = (padded.shape[1], padded.shape[0])
    over = (fixed.width - expected[0], fixed.height - expected[1])
    if 0 <= over[0] <= ROUNDING and 0 <= over[1] <= ROUNDING:
        fixed = fixed.crop((0, 0, *expected))
    if fixed.size != expected:
        raise SystemExit(
            f"decal exported {fixed.size}, expected {padded.shape[1::-1]}: not saved. The patch "
            "spilled past the image, which happens when the stroke comes within about twice "
            "its radius of an edge; rerun with --pad of at least twice the radius"
        )
    p = args.pad
    fixed = fixed.crop((p, p, p + original.width, p + original.height))
    area = stroke_area(stroke_points, args.radius, original.size)
    before = pure_red(np.asarray(original)[area])
    after = pure_red(np.asarray(fixed)[area])
    if after - before > MASK_RED:
        raise SystemExit(
            f"the stroke area came back {after:.0%} pure red (decal's brush mask, not a fix): "
            "not saved. Rerun; if it repeats, update the decal CLI"
        )
    fixed.save(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
