---
name: essay-covers
description: How to find, generate, composite and fix a cover image for a hails.info essay, and present the candidates as a mood board the author can add to. Use when an essay needs a `cover:`, when asked to suggest, mock up or generate cover images, to build or update a cover mood board, to fix a flaw in a generated image, or to search same.lens for cover material. Not for figures inside an essay (use essay-charts).
---

# Essay covers

A cover is a landscape JPEG of about 1600x880 beside the essay, referenced from its frontmatter as `cover: /src/content/writing/<slug>/cover.jpg` (AGENTS.md "Cover media" has the rules). Look at the covers that set the house style before starting:

- `lares-s1/opening.webp`: three Haeckel-style specimens, each cut off by a flat-coloured panel.
- `nominative-determinism/cover.jpg`: three portrait cards in a row.
- `for-the-sabrinas/cover.jpg`: three garment bags on one rail; the third is missing.
- `words-to-unmask/cover.jpg`: three portraits with black redaction bars; the third bar has swung off her face.
- `gpt-at-mit/cover.jpg`: three iceberg tips above a straight waterline; the third has nothing underneath.

Two designs from the gpt-at-mit board that the author rated strong but didn't pick, in `examples/`:

- `gpt-at-mit-writing-automaton.jpg`: three children writing at desks, seen from behind on one Prussian-blue ground; the third is the Jaquet-Droz Writer, his back open on brass clockwork.
- `gpt-at-mit-hollow-socrates.jpg`: one marble bust three times on chalkboard green; the third is a thin, empty shell.

On the same board, black-ink parrot engravings on MIT cardinal were rejected as too low in contrast.

## What a cover looks like

- **Three of something, and the third is different.** A triptych of panels or three objects in a row. The difference in the third panel is the essay's point: the mask that slips, the bar that swings away, the empty hanger. Look for the essay's own arc of three (a tweet, a paragraph, an essay) or its finding (one in three gets caught).
- **The first two are alike, not identical.** The second can be a step towards the third: a rusted axe head, a half-ground one, a sharp one; a shallow notch, a deep cut, a log cut through. Two pixel-identical panels read as filler, and the author asked for the progression.
- **Simple.** One subject per panel on a flat, evenly lit ground, with little fine detail; it has to read as a thumbnail. Three ground colours or one continuous ground both work.
- **Saturated colour and high contrast,** in a palette taken from the essay's own world: two or three colours, not grey or washed out. Black is right for a redaction bar.
- **Some lowbrow beauty, intellectual-coded.** Famous paintings, old engravings, beautiful faces, surreal conceptual photography, sculpture, objects. Not modernist abstraction.
- **One identity across the three panels:** the same hand, framing, scale and lighting.
- **A look of its own.** Each essay's cover must not look like the others'. See "Variety across essays".
- **No text in the image.** A text panel is unreadable at the size covers are shown.
- **No cut-outs.** A face seen through a shape cut in a flat colour looked cheap. A whole picture with something done to it (a mask, a bar, reeded glass) did not.
- **Follow the motif, not the brief's literal symbol.** A triangle motif forced into every design read as a gimmick; the masks it was attached to were the idea.

## Variety across essays

The house identity is the structure (three of something, the third different), never a palette, a sitter or a medium. The covers that set it look nothing alike: black and ochre specimens, black-and-white portrait cards, pink garment bags, oil portraits on blue, teal and red. When 26 essays were covered in one go, the first workers reached for words-to-unmask's look, the Pre-Raphaelite redhead on ultramarine, teal, vermilion and saffron, and the author flagged the whole batch as samey.

- **Palette from the essay.** The colours of its subject (a casino's felt and brass, Mars rust, a lab's steel and enamel), not the four from words-to-unmask.
- **No recurring sitter.** Never reuse a person from another essay's cover; if a person is the subject, make them belong to this essay, or use no person at all.
- **Vary the medium** across a board: engraving, photograph, sculpture, diagram, collage, a famous painting, objects. At most one design per medium.
- **Vary the composition:** three panels, three objects in one scene, one object three times, a single image in three parts.
- **Vary the idea, not just the look.** A whale shark bursting from a tuna tin repeated the octopus escaping its jar in another essay, in a new palette. Compare concepts against recent covers too.
- **Parallel workers can't see each other.** Two workers covering different essays at the same time both picked Athenian owl coins. A coordinating run should keep a list of taken subjects and media, send it to the workers still running, and check new picks against each other.
- **Engravings in one look:** black ink multiplied onto a flat colour makes every engraving cover alike. Keep the figures paper-white and colour only the paper round them, or pick another medium.
- **Each step must show at thumbnail size.** A painting voxelised at 60 columns looked the same as the painting; push a step until it reads small.
- **Check before you share:** put the new board beside two or three recent covers and redo any design that could swap places with one of them.

## Working with the author

The author reviews fast and specifically, mostly in Slack, often several messages while you work. Fold each note in and show the result.

- **Start from their inspiration.** They collect images on a same.lens board (`samelens.hails.info/?p=col_…`). Read it, and pass its images as references when generating (see "Generating panels"). Designs that drifted from the board were the complaint, not the prompt wording.
- **Keep a same.lens references board for every essay,** named `<slug> references`, even when the author has a board of their own. It holds at least 10 reference images found for the essay, every inspiration image (the author's board items, the house-style covers in the mood board's strips, the paintings and finds passed as `refs`) and every generated image, failed panels included. Make it at the gather step, before generating, and add each round's panels to it as they come back, so the author sees everything the covers were made from in one place. Send its link with the mood board.
- **First round: three to five very different designs.** Not variations of one idea. Then iterate on the ones they pick.
- **Every round has a cute design and a funny one:** at least one design that is unashamedly cute (a round, wide-eyed animal, a delighted face) and at least one that makes the reader smile at a joke: a third panel that is absurd, cheeky or caught in the act, such as a leopard cub tumbling on a filing cabinet, swiping at the key everyone else locked away. One design can't count as both. A concept that only explains the essay is not enough. On isogram-synthid, a first round of clever concepts (a watermark fading from three sheets, the essay's own black square) lost to a black leopard cub whose hidden "ghost rosettes" appear in the third panel, the way SynthID shows in Gemini's black square. The author asked for the cuteness and joy of the round's two leopards, and for designs that amuse.
- **Every design shows its sources:** each generated panel and reference image it used, so the author can see where it came from and ask for a variant.
- **Share images, not just links.** Attach the board and the strongest designs to the Slack message (`slack.py messages reply … --file`), with a CDN link to the full board.
- **Quote the cost** of a generation round before running it (see "Models and cost").
- **When they pick one,** install it, push, wait for the production deploy, check the page's `og:image` is the new cover, and tell them it is live.

## Workflow

Keep each essay's files in `.data/covers/<slug>/`: `refs/` (board items, finds, public-domain paintings), `generated/` (raw panels), `designs/` (finished covers), `tools/` (the specs that made them) and `board.json`. `examples/` holds the words-to-unmask set as a working model.

1. **Read the essay** and write three or four concepts, each a sentence on what the three panels are and what the third says.
2. **Gather references.** Download the author's board (`GET https://samelens.hails.info/api/saved/<col_…>?limit=200`, then each item's `image_url`). Search same.lens for more (`https://samelens.hails.info/AGENTS.md`). Public-domain art from Wikimedia Commons needs no generation and raises no licensing question, but Wikimedia rate-limits gantry workers hard (HTTP 429 after two or three files, `Retry-After` up to 600 s). What worked:
   - One batched `api.php` query (`prop=imageinfo`, every title in one call, `iiurlwidth=960` or `1920`) to get each file's `thumburl`, then fetch those, about 20 s apart. Thumbnails now come from `thumb.wikimedia.org`; hand-built `upload.wikimedia.org/thumb/…` paths answered 400, and odd widths such as 2000 answer 429. `Special:FilePath` also rate-limits and ignored `?width`.
   - Send a User-Agent with a contact URL, and check the file's first bytes: a 429 page saved as `.jpg` looks like a download.
   - Check the picture, not the file name: rawpixel's Audubon uploads are numbered by rawpixel, not by plate (its "341" is a bittern).
   - Prefer the Cleveland Museum of Art's open-access API (CC0) for museum objects and paintings. `images.print.url` gives about 3400 px with no rate limit seen, and its coins, fans and cutlery made three of the variety pass's picks. The Met's image host blocks bots. SIMBAD is unreachable from workers; Wikipedia's infoboxes carry star data such as Hipparcos proper motions.
   - Check a painting isn't a nude before building on it, and paint out maker's marks on museum objects: they read as text.
   - **Start the references board.** Write one same.lens query per line (the essay's own scenes, each concept's subject and medium), run `samelens_search.sh queries.txt refs/samelens 3`, tile `refs/samelens/thumbs/` with `contact_sheet.py` and look at it. Keep at least 10 hits that fit; most text searches return a few off-topic ones. List them as `item:<source>/<id>` lines with the inspiration images' paths, and run `samelens_collection.sh list.txt "<slug> references"`. Keep the `col_…` id it prints in `NOTES.md`.
3. **Generate panels,** one per call, with references: `scripts/generate_panels.py`. Add every panel to the references board (`samelens_collection.sh panels.txt col_…`) after each round, failures too.
4. **Composite and treat in code,** never in the prompt: `scripts/triptych.py`, `scripts/treatments.py`.
5. **Fix small flaws with decal** rather than regenerating: `scripts/decal_fix.py`. To extend a subject or clean up an edge, clone in code first, then blend with decal (see "Cleaning up edges: clone, then brush").
6. **Build the mood board** from `board.json`: `scripts/moodboard.py` for a JPEG to share, `scripts/decal_board.py` for an editable canvas the author can add to.
7. **Install the chosen cover** as `src/content/writing/<slug>/cover.jpg` and add the `cover:` line. A frontmatter edit plus its image goes straight to `main`. Check the path first: steve-jobs already had an in-body figure called `cover.jpg`, so a new cover there needs another name.

## Utilities

Run each from the repo root with `uv run .agents/skills/essay-covers/scripts/<script>`: `generate_panels.py` finds its cache through git, which fails inside `.data`. Each script's docstring has its full usage.

| script | does |
|---|---|
| `generate_panels.py specs.json out/` | Generates panels from a JSON spec, with reference images and chaining; every call is cached with emboss |
| `triptych.py out.jpg a b c [--focus 0.5,0.3,0.5] [--overlay cut.png@p3,dx,dy]` | Lays three panels into one 1599x880 cover; `--focus` moves each crop off centre (0 left, 1 right); `--overlay` lays a cut-out subject back in register with its panel, nudged across a seam |
| `fit_cover.py in out.jpg [--focus 0.5,0.5]` | Fits one image (a single scene in three parts, a painting, a code drawing) to the 1599x880 cover |
| `cutout.py in.png out.png [--tolerance 38] [--per-row] [--close 7] [--fill-holes] [--polygon x,y …]` | Cuts a subject off a flat ground by colour key (ground between an octopus's legs included), for `--overlay`; `--per-row` for grounds that shade top to bottom, `--fill-holes` for glossy subjects |
| `treatments.py bars out.jpg a b c --eye-top … --eye-bottom …` | Black redaction bars over three portraits; the third hinged and swung down |
| `treatments.py reeds out.jpg portrait` | One portrait behind heavy reeded glass, light reeded glass, then clear |
| `relight.py cover.jpg out.jpg [--ground r,g,b]` | Relights three panels' wall to one light, so a shared wall shows no seams |
| `decal_fix.py in.png out.png --stroke x,y … --radius 30 [--pad 80]` | Paints out a small flaw with decal's on-device inpainting (its magic brush), at the image's own size; `--pad` for flaws near an edge |
| `clone_across.py in out.png --cut 533 [--cut 1066] [--toward right] [--subject below] [--rows 560:880]` | Carries a subject that stops dead at a seam (a sleeve, leg, tail or rail) on across it to the image edge, cloned along its own fitted edge; then blend the join with `decal_fix.py` |
| `moodboard.py board.json out.jpg` | The mood board as one JPEG: inspiration strips, then each design with its sources |
| `decal_board.py board.json [--room url] [--only "label" …]` | The same board laid out on a shared decal.sh canvas; prints the room URL. With `--room`, a later round goes below what's there; `--only` names the new designs so round one isn't laid out again |
| `samelens_collection.sh list.txt "name"\|col_…` | Saves images (URLs, files or `item:<source>/<id>`) into a new public collection, or adds them to an existing one |
| `samelens_search.sh queries.txt out/ [hits]` | One signed-out same.lens text search per line; writes `out/hits.tsv` (query, `item:` ref, thumbnail, title) and downloads the thumbnails |
| `contact_sheet.py out.jpg img … [--cols 6] [--width 300]` | Tiles images with their file names, to choose references from a search's thumbnails |

The decal scripts need the `decal` CLI: `curl -fsSL https://decal.sh/install.sh | sh`. In a gantry worker its pinned Chromium differs from the image's, so install with `PLAYWRIGHT_BROWSERS_PATH=$HOME/.decal/ms-playwright` (export it when running the scripts too) and `DECAL_SKILL_DIRS=/tmp/decal-skill`, or the installer writes its own skill into `~/.claude/skills`. The scripts pass their session as `DECAL_SESSION`; some CLI builds reject or ignore a `--session` flag. Write ML points as `--points=<json>`, with the equals sign. To check a room, open it in a fresh session (`DECAL_SESSION=check decal open <url>`): the worker's browser has no WebGPU, so it can't open rooms. Read `decal state`, and export record by record (`select.set`, then `export.png --scope selection --out f.png`) or with `export.svg`. A whole-room `export.png` can come back blank, and without `--out` it prints base64 instead of writing a file.

same.lens lists a collection newest first: add the recommended design last. Its API answers 403 to Python's default `urllib` User-Agent, so set one.

## Generating panels

`specs.json` is a list of `{"name", "prompt", "aspect", "refs", "model"}` (`examples/panels.json` has a set). Each `refs` entry names an earlier panel or an image path (PNG, JPEG or WebP).

- **Use `"aspect": "2:3"`:** a 2:3 panel crops to a third of the cover with little loss.
- **Put the inspiration in `refs`.** A board image as a reference carries a style that words lose: the goldfish-bag head, the origami mask and the fingerprint face all came out close to the board once their images were refs.
- **Chain for identity.** Give panels two and three the first panel as a ref, with "exactly the same style, framing, scale and lighting as the reference image". A middle panel chained to the first often comes back as a copy; anchor it on the third panel instead, or give it both. The model moves props but not people: to move a figure, do it in code (mask it off the flat ground, refill, paste it elsewhere, then `decal_fix.py` the seam).
- **Regenerate only the bad panel,** with a panel that got it right as its ref.
- **Turn a copy into a progression** by passing the finished image back as the ref with "Exactly the same picture as the reference image … Change only the MIDDLE <subject>", then the first and third described as they are. On sharpen-your-axe this kept layout, scale and the outer two subjects in all three designs it was tried on (one call each), and changed only the middle one.
- **A single image of three subjects splits into panels at one scale.** Crop three windows of the same size, one centred on each subject, and the panels share the image's scale for free; `cutout.py` each to re-ground them or to lay one across a seam.

What the model gets wrong, and the wording that fixed it:

- **Inset rectangles and gilt frames** appear behind the sitter. Say "ONE single plain, flat, evenly lit <colour> colour from edge to edge, with no inset panel or vignette. No picture frame, no border".
- **Geometric props drift.** A "triangle mask" came back as a cone, then a double-peaked M. Spell the shape out ("ONE flat triangle, apex pointing up, flat edge at the bottom; completely flat, like card").
- **Plain faces.** "In the manner of Botticelli" alone gave a plain sitter; naming two painters ("Botticelli's Venus crossed with Rossetti") gave a striking one. Name painters that suit this essay, not those two every time.
- **Forged signatures.** A panel "in the style of" a named painter came back signed with his name ("F. Hodler.") despite "no signature" in the prompt. Paint it out with `decal_fix.py` before anyone sees the panel; a design should never pass a generated image off as the painter's.
- **Paintings come back as photographs.** Painting prompts and painting refs drift to stock photos. Say "An OIL PAINTING on canvas, visible brushwork, NOT a photograph".
- **Objects turn into lookalikes.** A compass became a pocket watch; describe what makes the object itself (needle, rose, no clock hands).
- **A different sitter in each panel** needs "a different young woman painted in exactly the same style, framing, scale and lighting as the reference image", plus her hair, gown and background colour.
- **Grey references.** Board images are often grey or dark. Keep the reference and say "instead of the grey haze, the backdrop is ONE plain, flat, evenly lit saturated <colour>"; the subject and style carry over and the colour follows the words.
- **Steps come out the same.** "Many hands" then "two hands" gave near-identical panels. Make each step a plainly different state, and give counts ("exactly THREE hands", "NO hands anywhere").
- **Ruled borders on engravings.** Engravings came back with a ruled border despite "no border". Crop or paint it out in code.
- **Nudes.** Statues and figures in a classical style came back nude, explicitly so in one case. Ask for them clothed or draped, and look at every panel before it goes on a board.
- **Sizes in words are ignored.** "A rod half the picture width" came out at whatever length the model liked, and a long prop then collided with a subject crossing the seam. Fix placement in code (`--focus`), or pick a middle subject that leaves the seam clear.
- **Ground drift.** Panels chained for one continuous ground drift a few shades apart and leave faint seams, and each panel lights its wall from its own top-left, so the gradient restarts at every seam. For a lit wall or backdrop, run `relight.py` on the composited cover: it fits each panel's wall light, relights all three to one light that varies only with height, ramps out what step is left, and keeps the subjects' shading and shadows. On a synthetic test it cut the seam step from 48 to 2. Don't relight a painted ground: on an oil-painting triptych it streaked the brushwork purple and yellowed the skin; leave the slight seams. For a flat colour, re-ground in register instead: `cutout.py` each panel, then lay it on a plain panel with `triptych.py --overlay cut.png@pN,0,0`.
- **Tilted objects in one image.** When one generated image holds three tilted objects with screens or labels to fill in code, read each object's geometry off a grid separately and rotate the drawn content to match it.
- **Subjects at the edge.** A fin or tentacle that touches its own image edge shows a straight cut once moved. Ask for a margin beyond the subject's tips, and check the cut-out's extent against the source edges.

Recipes for treatments the workers built in code:

- **Recolour glass:** divide the photograph by its backdrop to get a transmission map, then multiply that over the new ground (the egg-test tumbler).
- **Engraving to blueprint:** plain inversion turns solid blacks into white slabs. Extract the lines and draw them white on blueprint blue (the Kellar levitation).
- **Wide objects by a shared anchor:** align cut-out objects on one point, such as the pivot of three fans, rather than on their boxes.
- **The essay's own data as the picture:** a fan closed to the paper's ratios, a ridgeline drawn from the survey, a Galton board fed the essay's examples, the stars' measured drift.

## Treatments in code

Anything drawn over a picture is code, never a prompt: a generated bar or mask lands in the wrong place and can't be moved. Read positions off a labelled grid of the image itself (draw one with Pillow at full size; reading coordinates off a scaled preview put a stroke in the wrong place).

**Break the frame.** A subject that reaches over a seam (an octopus's legs into the next panel, a hand into the neighbour's space) reads better than three sealed boxes, and the author asked for it. Cut the subject out with a transparent background (`cutout.py` for a flat ground, decal's `image.cut-out-subject` for a painting), give its own panel a plain ground so it doesn't appear twice, and lay it back in register with `triptych.py --overlay cut.png@pN,dx,dy`. In-register keeps it the same size as the other panels' subjects; a jar sized by eye came out bigger than its neighbours, and the author caught it. Keep the nudge small: a subject the model cut off at its own image edge shows that cut once moved inwards. The codenames octopus: `cutout.py oct-3.png cut.png`, then `triptych.py cover.jpg oct-1.png oct-2.png red-ground.png --overlay cut.png@p3,-40,0`, and its legs reach into the middle jar's panel. Check the cut-out's edge at full size on its new ground: the default `--tolerance 38` left a rim of the old rust ground round a pale engraved axe head laid on blue, 70 ate into its dark hatching, and 50 was clean.

A break needs two different grounds to cross. On one continuous ground, or where the third panel's ground matches its neighbour's, there's no seam to see; darken one panel or keep the break for a three-ground design. For a collage made in code rather than cut from a panel, use the absolute form, `--overlay cut.png@x,y,width`. A subject lying over light, busy scenery cuts out badly (the mouse lost its tail): regenerate it whole on a flat ground, key it, then lay it on the scene.

**Redaction bars** (`treatments.py bars`), as the author settled them:

- **Black and wide:** wider than the face, and on the same eye line in every panel.
- **Centred on the panel,** not on the face. A static bar never crosses a seam.
- **The third bar is hinged:** at its top-left corner, by default, placed on something in the picture (`--hinge-x` at the edge of the sitter's hair). It swings down (`--swing`, 62° for words-to-unmask), and only the swung bar may cross into the middle panel.

**Reeded glass** (`treatments.py reeds`) works best on a famous painting (Girl with a Pearl Earring, Botticelli's Venus, the Mona Lisa): the face stays recognisable through heavy reeds, which is the point when the essay is about recognition.

## Fixing small flaws with decal

decal.sh is an on-device image editor with inpainting (the editor's "magic brush", `image.inpaint` in the CLI), background removal, subject cut-out and content-aware resizing, all scriptable through its CLI (`decal guide`). Use it for small infills: a stray finger, a ribbon end, a seam, a smudge, the edge of an inset panel. `decal_fix.py` pins the image at 1:1, inpaints along a stroke given in the image's own pixels, merges the patch back into the image and exports it at its own size. The first run downloads the model, and each fix takes up to a minute without a GPU.

Its limits:

- **Large areas:** recolour a whole background in code or regenerate the panel; inpainting a whole inset rectangle is too much for it.
- **Edges and seams:** a stroke within about twice its radius of the image edge makes the patch spill past the image. Pass `--pad` (at least twice the radius): the image is padded by repeating its edge pixels, fixed, then cropped back. A stroke that runs down to the bottom edge can need far more: radius 16 with `--pad 48` still spilled by 24 px, and `--pad 110` worked. A wide edge strip can still come back with a made-up ledge, so regenerate big edge flaws. Fix each panel before compositing; a stroke across a triptych seam pulls one ground colour into the other.
- **Tiny specks:** one came back as a grey ghost, and a small radius ate nearby linework. Copy a clean patch over a speck in code.
- **Its brush mask:** two workers saw the red brush mask saved instead of a fix. `decal_fix.py` now refuses to save when the stroke area comes back solid red.
- **Old paintings onto a new ground:** `image.remove-background` mattes them badly (it kept only a face, or dropped a cloak), and `image.cut-out-subject` fails on dark, low-contrast figures in genre paintings (one boy came out half transparent; a toddler's cut took his mother's hands). Flood-fill the painting's dark ground in code, or use `image.cut-out-subject --points=<json>` with an alpha levels curve.

### Cleaning up edges: clone, then brush

The magic brush fills a stroke from what surrounds it, and the ground nearly always surrounds it. So it blends and removes well: a seam line, a kink in an edge, a stray finger. It can't add subject. Brushed over the gap where a sleeve should carry on past a seam, it painted the gap blue.

So split any edge job into two steps:

1. **Supply the pixels in code.** Copy the subject from itself, so the new part keeps its real edge and shading. For a subject that stops dead at a seam or the image edge, `clone_across.py` fits the subject's open edge on the columns before the cut, then carries one column from just inside the subject along that line. It repeats that column along the clone's length, which suits a plain sleeve or rail; a patterned subject or a long run comes out too smooth, so regenerate those. For a speck or a hole, copy a clean patch from beside it. Never paint flat colour; a flat fill reads as a cut-out at full size.
2. **Blend the joins with the magic brush.** Run `decal_fix.py` along the join with a small radius (12 to 20 px for a seam, about 9 for a bump in an edge). With subject on both sides of the stroke, it fills subject. A stroke that crosses an edge between subject and ground redraws that edge smoothly.

Check each join at full size on a crop about 130 px across. A whole-cover preview hides a 1 px seam line and a small bump in an edge.

The worst-present black-envelope design: three gloved arms rise from the lower right of their panels, and the first two stopped at the seams in vertical lines. `clone_across.py cover.jpg cloned.png --cut 533 --cut 1066 --rows 560:880` carried both sleeves to the bottom edge. That left a faint line at each seam and a small bump where the clone met the original edge. `decal_fix.py` down each seam (radius 16, `--pad 110`) and over each bump (radius 9) removed both. The same method fits a tail, a branch or a rail: `--toward left` for a subject that continues leftwards, and `--subject above` for one that hangs from its edge.

## Mood boards

`board.json` drives both board scripts (`examples/board.json`): a title and subtitle, inspiration `strips` (the covers that worked, the author's board), then `designs`, each with `label`, `image`, `note` and `sources`. Put the chosen or strongest design first and every generated panel and reference in its `sources`.

- `moodboard.py` renders the JPEG to upload with the `cdn-upload` skill and attach in Slack.
- `decal_board.py` lays the board out on a shared decal.sh room (`decal.sh/r/…`, editable by anyone with the link). The author can drag in images, comment on a design or fix one by hand. `--room <url>` lays a later round out below what's already in the room. Keep every round in the one `board.json` and name the new designs with `--only "<label>"` (repeat it); without `--only` the whole board is laid out again, which six workers tripped over. Labels and notes wrap to their column, and transparent cut-outs keep their transparency.
- `samelens_collection.sh` builds two same.lens collections per essay: `<slug> covers`, the finished designs, and `<slug> references`, the references board (see "Working with the author"). Given the author's own board's `col_…` id, it also adds every original image (generated panels, paintings, same.lens finds as `item:` lines) there. Signed-in uploads are stored as items (same-lens#77) and only their owner sees them, even in a public collection. It needs `SAMELENS_TOKEN`, a per-run secret on the `daniel@hails.info` profile, so run it from a run spawned on that profile.

## Models and cost

`model` defaults to `gemini-3-pro-image` through Google (`GEMINI_API_KEY`); `openrouter:<id>` routes through OpenRouter (`OPEN_ROUTER_API_KEY`). Every call is cached with emboss in the main checkout's `.data/cache/essay-covers`, keyed on the model, prompt, aspect and reference bytes, so a re-run is free; `EMBOSS_CACHE_ONLY=1` proves it by raising on any panel that would cost money.

- **Cost:** Google lists `gemini-3-pro-image` at about 13.4¢ an image (1,120 output tokens at \$120/M) and `gemini-3.1-flash-lite-image` at about 4¢. Quote the list price, not a run's ledger: until turnstile#159 the gateway billed image tokens at the \$12/M text rate, so gantry's compute budgets showed about a ninth of the real cost. The 26-essay round's 348 calls showed \$5.48 and cost about \$45 at list.
- **Cheaper drafts:** draft on Flash-Lite, then make the finals on Pro. The author suggested this ladder; it is untested.
- **When generation stops:** an HTTP 402 from Google means the prepaid credits are used up; that is the operator's spend limit. Stop generating, don't switch to another provider, tell the operator, and finish with what needs no generation. In the 26-essay round, six boards were built entirely that way after the credits ran out (and a seventh finished that way), and several picks came from it:
  - **Public-domain art:** Fayum portraits gilded in code; Dürer's rhinoceros meeting Oudry's Clara; heraldry SVGs from Commons recoloured.
  - **Code drawings:** a woodblock landscape drawn from the essay's own data; a Galton board; a diagram.
  - **Code treatments of a famous image:** Hokusai's wave rebuilt from 7, then 22, then all its frequencies; a painting voxelised or posterised; reeded glass; a museum photo of a barometer with its needle redrawn in each panel.
  - **The essay's own figures,** laid on new grounds.
  - Specify the generated designs the limit cut short, so a later run can make them.
- **Other models:** in November 2026 OpenRouter's GPT Image 2 (`openai/gpt-5.4-image-2`) answered 404 "ZDR violation". The account's zero-data-retention setting excludes its one endpoint, and a request-level `provider.zdr: false` does not override it. MAI-Image-2.7 is not on OpenRouter. Midjourney has no official API, so use it only by hand.
