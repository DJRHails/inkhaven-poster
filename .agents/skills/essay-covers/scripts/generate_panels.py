# /// script
# requires-python = ">=3.13"
# dependencies = ["emboss==0.12.2", "httpx==0.28.1"]
# ///
"""Generate cover panels with Gemini's image model, one panel per call, cached with emboss.

Usage: uv run generate_panels.py <specs.json> <out_dir>

Each spec is ``{"name", "prompt", "aspect", "refs"?, "model"?}``. ``model`` defaults to Gemini's
``gemini-3-pro-image`` (``GEMINI_API_KEY``); ``openrouter:<model id>`` sends the panel through
OpenRouter instead (``OPEN_ROUTER_API_KEY``), e.g. ``openrouter:openai/gpt-5.4-image-2`` for GPT
Image 2. Each entry of ``refs`` names an earlier
panel in the same file or a path to any image, passed as reference images in order. Chaining
every panel to the first one keeps a face consistent across a triptych; an inspiration image
(a same.lens board item) as a ref carries its style far better than words do. Panels with no
earlier-panel refs run concurrently; the rest wait for theirs.

Each provider call (``gemini_panel``, ``openrouter_panel``) is cached with emboss in the main
checkout's ``.data/cache/essay-covers``, so a re-run with the same model, prompt, aspect and
reference bytes costs nothing. ``EMBOSS_CACHE_ONLY=1`` proves it: any uncached panel raises
instead of paying.
"""

import asyncio
import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import httpx
from emboss import SqliteCache, cached

MODEL = "gemini-3-pro-image"
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
OPENROUTER_API = "https://openrouter.ai/api/v1/chat/completions"
TIMEOUT_S = 240  # a Pro image call took 20-60 s in testing; leave room for slow ones
SPEC_KEYS = {"name", "prompt", "aspect", "refs", "model"}


def cache_dir() -> Path:
    """The main checkout's .data, shared by every worktree of the repo."""
    common = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return Path(common).parent / ".data" / "cache" / "essay-covers"


CACHE = SqliteCache(str(cache_dir()))


def mime_type(image: bytes) -> str:
    return {b"\xff\xd8\xff": "image/jpeg", b"RIF": "image/webp"}.get(image[:3], "image/png")


async def render_panel(model: str, prompt: str, aspect: str, refs: tuple[bytes, ...]) -> bytes:
    """Route a panel to its provider: ``openrouter:<id>`` via OpenRouter, else Gemini direct."""
    if model.startswith("openrouter:"):
        return await openrouter_panel(model.removeprefix("openrouter:"), prompt, aspect, refs)
    return await gemini_panel(model, prompt, aspect, refs)


@cached(CACHE)
async def openrouter_panel(model: str, prompt: str, aspect: str, refs: tuple[bytes, ...]) -> bytes:
    """One paid OpenRouter image call (e.g. openai/gpt-5.4-image-2). Returns image bytes."""
    content: list[dict] = [{"type": "text", "text": prompt}]
    for ref in refs:
        url = f"data:{mime_type(ref)};base64,{base64.b64encode(ref).decode()}"
        content.append({"type": "image_url", "image_url": {"url": url}})
    body = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": aspect},
    }
    headers = {"Authorization": f"Bearer {os.environ['OPEN_ROUTER_API_KEY']}"}
    async with httpx.AsyncClient(timeout=TIMEOUT_S) as client:
        resp = await client.post(OPENROUTER_API, json=body, headers=headers)
    resp.raise_for_status()
    for image in resp.json()["choices"][0]["message"].get("images", []):
        url = image["image_url"]["url"]
        return base64.b64decode(url.split(",", 1)[1])
    raise RuntimeError(f"{model} returned no image for prompt {prompt[:80]!r}: {resp.text[:500]}")


@cached(CACHE)
async def gemini_panel(model: str, prompt: str, aspect: str, refs: tuple[bytes, ...]) -> bytes:
    """One paid Gemini image call. Returns image bytes; raises on any response without one."""
    parts: list[dict] = []
    for ref in refs:
        parts.append(
            {"inline_data": {"mime_type": mime_type(ref), "data": base64.b64encode(ref).decode()}}
        )
    parts.append({"text": prompt})
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect},
        },
    }
    headers = {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}
    async with httpx.AsyncClient(timeout=TIMEOUT_S) as client:
        resp = await client.post(API.format(model=model), json=body, headers=headers)
    resp.raise_for_status()
    for part in resp.json()["candidates"][0]["content"]["parts"]:
        data = part.get("inlineData") or part.get("inline_data")
        if data:
            return base64.b64decode(data["data"])
    raise RuntimeError(f"{model} returned no image for prompt {prompt[:80]!r}: {resp.text[:500]}")


async def run(specs: list[dict], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    tasks: dict[str, asyncio.Task[Path]] = {}

    async def panel(spec: dict) -> Path:
        refs = []
        for ref in spec.get("refs", []):
            path = await tasks[ref] if ref in tasks else Path(ref)
            refs.append(path.read_bytes())
        model = spec.get("model", MODEL)
        image = await render_panel(model, spec["prompt"], spec["aspect"], tuple(refs))
        dest = out / f"{spec['name']}.png"
        dest.write_bytes(image)
        print(dest)
        return dest

    for spec in specs:
        if unknown := spec.keys() - SPEC_KEYS:
            raise SystemExit(
                f"{spec.get('name')}: unknown spec keys {sorted(unknown)}; "
                f"a spec takes {sorted(SPEC_KEYS)} (a single `ref` is now a `refs` list)"
            )
        for ref in spec.get("refs", []):
            if ref not in tasks and not Path(ref).exists():
                raise SystemExit(
                    f"{spec['name']}: ref {ref!r} is neither an earlier panel nor a file"
                )
        tasks[spec["name"]] = asyncio.create_task(panel(spec))
    await asyncio.gather(*tasks.values())


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    asyncio.run(run(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])))


if __name__ == "__main__":
    main()
