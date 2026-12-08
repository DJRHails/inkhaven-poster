# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0"]
# ///
"""Carry a subject that stops dead at a vertical cut on across the cut, to the image edge.

Usage: uv run clone_across.py <in> <out.png> --cut 533 [--cut 1066] [--toward right]
    [--subject below] [--rows 560:880] [--tolerance 60] [--fit 60] [--backoff 24]

A sleeve, leg, tail or rail that runs out of its own panel ends at the seam in a straight
vertical line. For each --cut, this measures the subject's open edge (the boundary between it
and the ground) on the --fit columns before the cut and fits it as a line. Every pixel past the
cut on the subject's side of that line, out to the image edge, is then copied from one column
--backoff px inside the original subject, shifted along the line. The clone so keeps the
subject's real edge and its shading across its width, but repeats that one column along its
length: fine for a plain sleeve or rail, too smooth for a patterned subject or a long run.
Where a rising edge carries the source point off the image's far edge, it folds back inside
the run of subject (or of ground) that ends there, so a subject that fills to the edge stays
filled and the ground under a rail stays ground. What is left is a faint join at the cut and
any kink in the edge there: blend those with decal's magic brush (decal_fix.py), which is good
at joins and bad at inventing a subject (see SKILL.md "Cleaning up edges: clone, then brush").

--toward is the side the subject continues to (right or left of the cut). --subject says
whether the subject lies below its fitted edge (an arm rising into the picture) or above it (a
branch hanging down). --rows limits the edge search, to skip hands or props above the edge. A
pixel counts as subject when its colour is more than --tolerance from the ground, the median of
the four corners. Prints each cut's fitted edge and how far the clone reached.
"""

import argparse

import numpy as np
from PIL import Image


def ground_colour(img: np.ndarray) -> np.ndarray:
    corners = np.stack([img[0, 0], img[0, -1], img[-1, 0], img[-1, -1]])
    return np.median(corners, axis=0)


def edge_row(subject: np.ndarray, x: int, rows: tuple[int, int]) -> int:
    """The first subject row in column x, scanning down from the top of the search window."""
    hits = np.flatnonzero(subject[rows[0] : rows[1], x])
    if hits.size == 0:
        raise ValueError(
            f"no subject pixel in column {x}, rows {rows[0]}-{rows[1]}: check --cut, --rows "
            "and --tolerance against the image"
        )
    if hits[0] == 0:
        raise ValueError(
            f"column {x} is already subject at row {rows[0]}, the top of the search window, so "
            "the subject's open edge isn't inside --rows: narrow --rows to the edge, or pass "
            "--subject above if the subject hangs from its edge"
        )
    return rows[0] + int(hits[0])


def bottom_run(column: np.ndarray) -> int:
    """The first row of the run of subject (or of ground) that ends at the column's bottom."""
    breaks = np.flatnonzero(column[::-1] != column[-1])
    return column.size - int(breaks[0]) if breaks.size else 0


def fold(row: int, top: int, bottom: int) -> int:
    """Reflect a row that lies past bottom back and forth inside top..bottom."""
    span = bottom - top
    if span == 0:
        return bottom
    k = (row - bottom) % (2 * span)
    return bottom - min(k, 2 * span - k)


def clone(img: np.ndarray, cut: int, args: argparse.Namespace) -> np.ndarray:
    """Clone one cut, with the subject continuing right and lying below its edge."""
    height, width = img.shape[:2]
    distance = np.linalg.norm(img.astype(float) - ground_colour(img), axis=2)
    subject = distance > args.tolerance
    rows = (args.rows[0], min(args.rows[1], height))
    if cut - args.fit < 0:
        raise ValueError(
            f"cut {cut} is within --fit {args.fit} columns of the image edge"
        )
    xs = np.arange(cut - args.fit, cut - 2)
    ys = np.array([edge_row(subject, int(x), rows) for x in xs])
    slope, intercept = np.polyfit(xs, ys, 1)
    run_top = bottom_run(subject[:, cut - args.backoff])
    out = img.copy()
    x = cut
    while x < width:
        edge_y = slope * x + intercept
        if edge_y >= height:
            break
        t = x - cut + args.backoff
        for y in range(max(0, int(np.ceil(edge_y))), height):
            sy = round(y - slope * t)
            if sy >= height:
                sy = fold(sy, run_top, height - 1)
            if 0 <= sy < height:
                out[y, x] = img[sy, x - t]
        x += 1
    print(f"cut {cut}: edge y = {slope:.3f} x {intercept:+.1f}; cloned out to x = {x}")
    return out


def parse_rows(text: str) -> tuple[int, int]:
    start, end = text.split(":")
    return int(start), int(end)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("--cut", type=int, action="append", required=True)
    parser.add_argument("--toward", choices=["right", "left"], default="right")
    parser.add_argument("--subject", choices=["below", "above"], default="below")
    parser.add_argument("--rows", type=parse_rows, default=(0, 1 << 30))
    parser.add_argument("--tolerance", type=float, default=60)
    parser.add_argument(
        "--fit", type=int, default=60, help="columns before the cut to fit"
    )
    parser.add_argument(
        "--backoff", type=int, default=24, help="px back inside the subject"
    )
    args = parser.parse_args()

    img = np.asarray(Image.open(args.src).convert("RGB"))
    height, width = img.shape[:2]
    flip_x, flip_y = args.toward == "left", args.subject == "above"
    if flip_x:
        img = img[:, ::-1]
    if flip_y:
        img = img[::-1]
        args.rows = (height - min(args.rows[1], height), height - args.rows[0])
    for cut in args.cut:
        img = clone(img, width - cut if flip_x else cut, args)
    if flip_y:
        img = img[::-1]
    if flip_x:
        img = img[:, ::-1]
    Image.fromarray(np.ascontiguousarray(img)).save(args.dst)


if __name__ == "__main__":
    main()
