# /// script
# requires-python = ">=3.13"
# ///
"""Write round5.json: far-tail (p <= 0.05) and cute concepts, sharing one style/background suffix."""

import json
from pathlib import Path

HEAD = "inkhaven-book/generated/front-cracked-head-simple.png"
HAND = "inkhaven-book/generated/back-hand-nib-raised.png"
STYLE = (
    "In exactly the same engraving style, warm sepia-brown ink, line weight, cross-hatching and "
    "stipple as the reference image. "
)
CUTE = (
    "A charming, gentle storybook engraving in exactly the same warm sepia-brown ink, line "
    "weight, cross-hatching and stipple as the reference image, like a Victorian children's "
    "book plate: sweet, small and warm, never cartoonish or glossy. "
)
END = (
    " Simple and uncluttered, lots of empty paper; centred with a generous margin, nothing "
    "touches the image edge. Background: ONE plain, flat, evenly lit cream paper colour from "
    "edge to edge, no vignette, no frame, no border. No legible text, no signature."
)
SPECS = [
    ("front-tail-hourglass", HEAD, STYLE, "The head of a classical Greek marble statue of a young man in three-quarter profile, blank sculpted eyes, short curls, cut cleanly in half at the brow and made of glass like an hourglass: dark ink pours in a thin stream from the top of the skull down through the narrow neck, and below the broken marble neck it lands as a neat small stack of written pages."),
    ("front-tail-thirty-moons", HEAD, STYLE, "A single small antique writing desk with one lit candle and a chair, seen from the side, tiny in the lower middle of the picture. Above it, a wide arc of exactly thirty small moons crosses the sky from left to right, waxing from a thin crescent to full, each drawn in fine engraved line. Nothing else."),
    ("front-tail-clock-head", HEAD, STYLE, "The head of a classical Greek marble statue of a young man in strict side profile facing left, short curls, blank eye. Set flush into his temple is a small round clock face with Roman numerals, its two hands at one minute to midnight. Fine cracks radiate from the clock, mended with tiny stitches. The neck ends in a clean, plain broken marble edge."),
    ("front-tail-octopus", HEAD, STYLE, "An octopus in the manner of an old natural-history plate, sitting upright, each of its eight arms curled round a different writing tool: a feather quill, a fountain pen, a dip pen, a pencil, a brush, a stick of chalk, a typewriter key, a stylus. A single page lies beneath it covered in faint scribble. Elegant scientific engraving."),
    ("front-tail-hatching", HEAD, STYLE, "A large cracked egg, the top third of the shell broken away, and emerging from it the head of a classical Greek marble statue of a young man, blank sculpted eyes, short curls, as if just hatched. The cracks in the eggshell continue across the marble face, mended with tiny stitches. A few shell fragments lie at the base."),
    ("front-tail-beehive", HEAD, STYLE, "A cut-away engraving of a tall old-fashioned straw bee skep, opened to show its comb inside; each hexagonal cell holds a tiny writing desk with a tiny figure bent over a page. One or two bees carry folded letters out of the entrance. Precise natural-history plate."),
    ("back-tail-crane", HAND, STYLE, "The same cracked marble statue hand with its index fingernail a steel fountain-pen nib, open and raised, palm up, having just let go of a small origami crane folded from a handwritten manuscript page, which flies up and away above the fingers. The wrist ends in a clean, plain broken marble edge with nothing coming out of it."),
    ("front-cute-owl", HEAD, CUTE, "A small round owlet wearing a scholar's mortarboard cap a little too big for it, tassel hanging over one eye, perched on the rim of a glass inkwell, holding a feather quill in one foot with great seriousness. A drop of ink on its chest feathers."),
    ("front-cute-mouse", HEAD, CUTE, "A tiny field mouse in a waistcoat sitting at a writing desk made from a matchbox, writing with a feather quill twice its size by the light of a candle stub, a neat stack of thirty tiny finished pages beside it tied with string."),
    ("front-cute-bust", HEAD, CUTE, "A small, sweet, slightly chubby classical marble bust of a young person with short curls and a soft contented smile, eyes closed, wearing a graduation mortarboard at a jaunty tilt; one crack on the cheek is mended with a single small sticking plaster. The bust ends in a plain round marble base."),
    ("front-cute-hedgehog", HEAD, CUTE, "A little hedgehog sitting up on its hind legs, whose spines are all tiny feather quills and fountain pens bristling outward, holding a single folded page in its front paws and looking pleased with itself."),
    ("back-cute-cat", HAND, CUTE, "A small cat curled fast asleep on top of a tall, neat stack of finished manuscript pages, one paw resting on a feather quill, a capped inkwell beside the stack. Content and finished."),
]
out = [
    {"name": n, "aspect": "3:4", "refs": [ref], "prompt": style + body + END}
    for n, ref, style, body in SPECS
]
Path(__file__).with_name("round5.json").write_text(json.dumps(out, indent=2) + "\n")
print(len(out))
