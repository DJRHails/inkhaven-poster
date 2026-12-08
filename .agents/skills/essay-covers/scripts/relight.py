# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.5", "pillow==13.0.0", "scipy==1.18.1"]
# ///
"""Make three generated panels share one wall: relight each panel's ground to a single light.

Usage: uv run relight.py <cover.jpg> <out.jpg> [--ground r,g,b] [--hue-tolerance 0.07]

Each generated panel lights its own wall (usually from its top-left), so a triptych on what is
meant to be one wall restarts the gradient at every seam. For each third of the cover this fits
the wall's light as a quadratic in x and y (per channel, on wall pixels only), divides it out and
multiplies in one light that varies only with height, the same in every panel. It then measures
the step left at each seam, row by row, and ramps it out. Only pixels near the wall's hue
change, weighted softly, so the subjects keep their own shading and their shadows on the wall
keep their depth.

The wall colour is the median of the cover's four corners unless --ground gives it; the target
light runs from the wall's mean colour in the top tenth of the cover to its mean in the bottom
tenth. Run it on the composited triptych, before any overlay that crosses a seam. Use it for a
wall or seamless backdrop; panels meant to have three different grounds need no relighting.
Generalised from a bias-is-a-bad-word worker's tool (three birds at one bottle-green wall).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CORNER = 20  # px square sampled at each corner for the wall colour
FIT_WEIGHT = 0.95  # only pixels this surely wall-coloured fit the light
SEAM_REACH = 90  # px either side of a seam over which its step is ramped out
GREY_SAT = 0.1  # below this saturation a wall's hue is JPEG noise, not colour


def hue_sat(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    hsv = np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("HSV")).astype(float)
    return hsv[..., 0] / 256, hsv[..., 1] / 255


def wall_weight(rgb: np.ndarray, hue: float, sat: float, tolerance: float) -> np.ndarray:
    """1 on pixels of the wall's hue and saturation, 0 elsewhere, softened at the edges.

    Light scales a pixel's value but not its saturation, so the wall keeps the ground's
    saturation in light and shadow, and a subject of the wall's hue but another saturation (skin
    on a cream wall) stays out. A grey wall has no hue to key on, only its low saturation.
    """
    h, s = hue_sat(rgb)
    wall = np.abs(s - sat) < max(0.5 * sat, GREY_SAT)
    if sat >= GREY_SAT:
        distance = np.minimum(np.abs(h - hue), 1 - np.abs(h - hue))  # hue wraps round
        wall &= distance < tolerance
    return ndimage.gaussian_filter(wall.astype(float), 2.0)


def fit_light(rgb: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """A per-channel quadratic surface fitted to one panel's wall pixels."""
    height, width = weight.shape
    yy, xx = np.mgrid[0:height, 0:width].astype(float)
    x, y = xx / width, yy / height
    basis = np.stack([np.ones_like(x), x, y, x * y, x**2, y**2], axis=-1)
    pick = weight > FIT_WEIGHT
    if pick.sum() < 100:
        raise SystemExit("too few wall pixels in a panel: pass --ground or a wider --hue-tolerance")
    surface = np.empty_like(rgb)
    for channel in range(3):
        coef, *_ = np.linalg.lstsq(basis[pick], rgb[..., channel][pick], rcond=None)
        surface[..., channel] = basis @ coef
    return np.clip(surface, 4, 255)


def match_seam(img: np.ndarray, weight: np.ndarray, x: int) -> None:
    """Remove the step left at a seam: measure it per row on the wall, then ramp it out."""
    left, right = slice(x - 14, x - 3), slice(x + 3, x + 14)
    wl, wr = weight[:, left], weight[:, right]
    ml = (img[:, left] * wl[..., None]).sum(1) / np.maximum(wl.sum(1), 1e-3)[:, None]
    mr = (img[:, right] * wr[..., None]).sum(1) / np.maximum(wr.sum(1), 1e-3)[:, None]
    valid = (np.minimum(wl.sum(1), wr.sum(1)) > 5)[:, None]
    step = ndimage.gaussian_filter1d(np.where(valid, mr - ml, 0.0), 25, axis=0)
    offsets = np.arange(-SEAM_REACH, SEAM_REACH)
    ramp = np.clip(1 - np.abs(offsets + 0.5) / SEAM_REACH, 0, 1)
    sign = np.where(offsets < 0, 0.5, -0.5)
    cols = slice(x - SEAM_REACH, x + SEAM_REACH)
    img[:, cols] += step[:, None, :] * (ramp * sign)[None, :, None] * weight[:, cols, None]


def relight(rgb: np.ndarray, ground: np.ndarray, tolerance: float) -> np.ndarray:
    height, width, _ = rgb.shape
    ground_hue, ground_sat = hue_sat(ground.reshape(1, 1, 3))
    hue, sat = float(ground_hue[0, 0]), float(ground_sat[0, 0])
    weight = wall_weight(rgb, hue, sat, tolerance)
    band = max(height // 10, 1)
    top = (rgb[:band] * weight[:band, :, None]).sum((0, 1)) / max(weight[:band].sum(), 1e-3)
    bottom = (rgb[-band:] * weight[-band:, :, None]).sum((0, 1)) / max(weight[-band:].sum(), 1e-3)
    t = np.linspace(0, 1, height)[:, None, None]
    target = top[None, None, :] * (1 - t) + bottom[None, None, :] * t
    result = rgb.copy()
    third = width // 3
    for i in range(3):
        cols = slice(i * third, width if i == 2 else (i + 1) * third)
        panel = rgb[:, cols]
        panel_weight = weight[:, cols, None]
        relit = panel * target / fit_light(panel, panel_weight[..., 0])
        result[:, cols] = panel * (1 - panel_weight) + relit * panel_weight
    weight = wall_weight(np.clip(result, 0, 255), hue, sat, tolerance)
    for x in (third, 2 * third):
        match_seam(result, weight, x)
    return np.clip(result, 0, 255)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("cover", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--ground", help="r,g,b of the wall; defaults to the corners' median")
    parser.add_argument("--hue-tolerance", type=float, default=0.07)
    args = parser.parse_args()
    rgb = np.asarray(Image.open(args.cover).convert("RGB")).astype(float)
    if args.ground:
        ground = np.array([float(v) for v in args.ground.split(",")])
    else:
        c = CORNER
        corners = [rgb[:c, :c], rgb[:c, -c:], rgb[-c:, :c], rgb[-c:, -c:]]
        ground = np.median(np.concatenate(corners).reshape(-1, 3), axis=0)
    out = relight(rgb, ground, args.hue_tolerance)
    Image.fromarray(out.astype(np.uint8)).save(args.out, quality=92)
    print(args.out, "ground", ground.round().astype(int).tolist())


if __name__ == "__main__":
    main()
