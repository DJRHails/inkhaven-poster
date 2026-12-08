# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==13.0.0"]
# ///
"""Lay a mood board out on a decal.sh canvas the author can open, add to and fix by hand.

Usage: uv run decal_board.py <board.json> [--room new|<decal room URL>] [--session covers]
    [--only "<design label>" ...]

Reads the same board.json as moodboard.py. Opens a decal room (a new shared /r/ room by
default), places the title, each inspiration strip as a row, then every design two to a row
with its source images beneath it, saves the room and prints its URL. Given an existing room,
it lays the new round out below everything already there, so a second round never lands on
the first. Without --only it lays out the whole board again; to add a round, keep everything
in one board.json and name the new designs with --only (repeat it), which skips the strips. Labels and notes wrap to their column. Needs the `decal` CLI
(`curl -fsSL https://decal.sh/install.sh | sh`). Images are downsized to at most 1600 px before
import so the room stays light, and keep their transparency; the files on disk are untouched.

To check the room afterwards, open it in a fresh session (`decal open <url> --session check`).
In a gantry worker `decal export.png` of a whole room can come back blank, so export each record
(`select.set`, then `export.png --scope selection --out f.png`) or use `export.svg`.
"""

import argparse
import json
import os
import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image

MAX_SIDE = 1600
COVER_W = 1600
STRIP_H = 300
SOURCE_H = 260
GAP = 40
COLUMN_GAP = 160
ROW_GAP = 260
ROUND_GAP = 600  # space between an existing room's content and a new round below it
LABEL = "#1c1e3c"  # dark ink on decal's light canvas (export.png's background is transparent)
CHAR_W = 0.52  # a label character's width, as a fraction of its font size, for wrapping


class Decal:
    """Thin wrapper over the decal CLI for one session (passed as DECAL_SESSION)."""

    def __init__(self, session: str, scratch: Path) -> None:
        self.env = {**os.environ, "DECAL_SESSION": session}
        self.scratch = scratch

    def run(self, *args: str) -> dict:
        out = subprocess.run(
            ["decal", *args], check=False, capture_output=True, text=True, env=self.env
        )
        if out.returncode != 0:
            raise RuntimeError(f"decal {args[0]} failed: {out.stderr.strip()[-500:]}")
        return json.loads(out.stdout) if out.stdout.strip().startswith("{") else {}

    def image(self, path: str, x: float, y: float, height: float) -> float:
        """Place an image with its top-left at (x, y), `height` tall; return its width."""
        with Image.open(path) as im:
            transparent = im.mode in ("RGBA", "LA", "P")
            im = im.convert("RGBA" if transparent else "RGB")
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            small = self.scratch / f"{abs(hash(path))}.{'png' if transparent else 'jpg'}"
            if transparent:
                im.save(small)
            else:
                im.save(small, quality=88)
            width, px_height = im.size
        record = self.run("insert.image", "--data", f"@{small}", "--x", "0", "--y", "0")
        scale = height / px_height
        patch = {"transform": {"x": x, "y": y, "scaleX": scale, "scaleY": scale, "rotation": 0}}
        self.run("records.update", "--id", record["id"], "--patch", json.dumps(patch))
        self.run("select.none")
        return width * scale

    def text(self, text: str, x: float, y: float, size: int, width: float) -> float:
        """Place text wrapped to `width`; return the height it takes."""
        lines = textwrap.wrap(text, max(10, int(width / (size * CHAR_W)))) or [""]
        self.run(
            "insert.text", "--text", "\n".join(lines), "--x", str(x), "--y", str(y),
            "--fontSize", str(size), "--color", LABEL,
        )  # fmt: skip
        self.run("select.none")
        return len(lines) * size * 1.3

    def bottom(self) -> float:
        """The lowest edge of anything already on the board (0 for an empty one)."""
        records = self.run("state").get("records", [])
        return max((r["bounds"]["y"] + r["bounds"]["height"] for r in records), default=0.0)


def row(decal: Decal, paths: list[str], x: float, y: float, height: float) -> None:
    for path in paths:
        x += decal.image(path, x, y, height) + GAP


def lay_out(decal: Decal, board: dict, top: float, only: list[str]) -> None:
    full = 2 * COVER_W + COLUMN_GAP
    designs = board["designs"]
    if only:
        designs = [d for d in designs if d["label"] in only]
        y = top + decal.text(f"{board['title']}: new round", 0, top, 72, full) + 100
    else:
        y = top + decal.text(board["title"], 0, top, 72, full) + 10
        y += decal.text(board["subtitle"], 0, y, 36, full) + 100
    for strip in [] if only else board["strips"]:
        y += decal.text(strip["label"], 0, y, 40, full) + 20
        row(decal, strip["images"], 0, y, STRIP_H)
        y += STRIP_H + ROW_GAP
    cover_h = COVER_W * 880 / 1599
    for start in range(0, len(designs), 2):
        bottoms = []
        for i, design in enumerate(designs[start : start + 2]):
            x = i * (COVER_W + COLUMN_GAP)
            label_h = decal.text(design["label"], x, y, 40, COVER_W)
            decal.image(design["image"], x, y + label_h + 20, cover_h)
            sources_y = y + label_h + 20 + cover_h + 30
            row(decal, design.get("sources", []), x, sources_y, SOURCE_H)
            note_h = decal.text(design["note"], x, sources_y + SOURCE_H + 20, 30, COVER_W)
            bottoms.append(sources_y + SOURCE_H + 20 + note_h)
        y = max(bottoms) + ROW_GAP


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("board", type=Path)
    parser.add_argument("--room", default="new", help="'new' or a decal room URL to add to")
    parser.add_argument("--session", default="covers")
    parser.add_argument(
        "--only", action="append", default=[], help="lay out only this design label (repeat)"
    )
    args = parser.parse_args()
    board = json.loads(args.board.read_text())
    missing = set(args.only) - {d["label"] for d in board["designs"]}
    if missing:  # checked before opening a room, so a typo leaves no session behind
        raise SystemExit(f"--only names no design labelled {sorted(missing)}")
    with tempfile.TemporaryDirectory() as scratch:
        decal = Decal(args.session, Path(scratch))
        opened = decal.run("open", args.room, "--name", "essay-covers")
        existing = decal.bottom()
        lay_out(decal, board, existing + ROUND_GAP if existing else 0.0, args.only)
        decal.run("close")
    print(opened.get("url") or opened.get("room", {}).get("url") or opened)


if __name__ == "__main__":
    main()
