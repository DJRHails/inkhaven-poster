# /// script
# requires-python = ">=3.13"
# dependencies = ["emboss==0.12.2", "httpx==0.28.1"]
# ///
"""Re-render a chosen engraving at Gemini's 4K size for print, cached with emboss.

Usage (from the repo root): uv run upscale.py in.png out.png [aspect]

The 1K draft goes back to ``gemini-3-pro-image`` as the only reference, with a prompt asking for
the same picture with finer line work, and ``imageSize: 4K``. Shares the essay-covers cache dir.
"""

import asyncio
import base64
import os
import sys
from pathlib import Path

import httpx
from emboss import SqliteCache, cached

MODEL = "gemini-3-pro-image"
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
CACHE = SqliteCache(str(Path.cwd() / ".data" / "cache" / "essay-covers"))
PROMPT = (
    "Reproduce the reference image exactly, at higher resolution: the same engraving, the same "
    "composition, framing, subject, pose, every object and every crack and stitch in the same "
    "place, the same sepia ink on the same plain flat cream paper. Only make the engraved line "
    "work, cross-hatching and stipple finer and crisper, as a high-resolution scan of the "
    "original copperplate print. Change nothing else. No text, no border, no signature."
)


# fmt: off
# The emboss cache key is this function's source: keep the text the paid calls were made with.
@cached(CACHE)
async def gemini_4k(model: str, prompt: str, aspect: str, ref: bytes) -> bytes:
    """One paid Gemini 4K image call. Returns image bytes; raises on a response without one."""
    body = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": "image/png", "data": base64.b64encode(ref).decode()}},
            {"text": prompt},
        ]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect, "imageSize": "4K"},
        },
    }
    headers = {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}
    async with httpx.AsyncClient(timeout=300) as client:
        resp = await client.post(API.format(model=model), json=body, headers=headers)
    resp.raise_for_status()
    for part in resp.json()["candidates"][0]["content"]["parts"]:
        data = part.get("inlineData") or part.get("inline_data")
        if data:
            return base64.b64decode(data["data"])
    raise RuntimeError(f"{model} returned no image: {resp.text[:500]}")
# fmt: on


def main() -> None:
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    aspect = sys.argv[3] if len(sys.argv) == 4 else "3:4"
    if not (Path.cwd() / ".git").exists():
        sys.exit("run from the repo root, so the cache lands in the shared .data/cache")
    dest.write_bytes(asyncio.run(gemini_4k(MODEL, PROMPT, aspect, src.read_bytes())))
    print(dest)


if __name__ == "__main__":
    main()
