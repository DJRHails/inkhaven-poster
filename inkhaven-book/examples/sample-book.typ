// Sample compilation of the 6x9 in Inkhaven Graduation Book interior.
// Compile from the repository root:
//   typst compile --root . --font-path inkhaven-book/fonts inkhaven-book/examples/sample-book.typ inkhaven-book/out/sample-book.pdf

#import "../book.typ": *

#show: graduation-book.with(
  title: "Inkhaven",
  series: "The Inkhaven Residency · III",
  subtitle: "The Graduation Book · Fall 2026",
  imprint: "Lighthaven · Berkeley, California",
)

#essay(
  title: "On Finishing",
  author: "Example Resident",
  blog: "example.blog",
  date: "November 2026",
)[
  For thirty days, forty-two writers at Lighthaven published a post before every
  midnight. A deadline that recurs thirty times in a row stops feeling like an
  emergency and starts feeling like weather. You notice when you are stalling,
  which drafts are disguising a lack of thought with extra paragraphs, and how
  much clearer an argument becomes once you cut the throat-clearing.

  A printed book asks for something different from a blog post. On screen, every
  essay lives in a single infinite ribbon; on paper, the page turns back at you
  in spreads, with a gutter down the middle and an edge you can hold with your
  thumb. Setting forty-two essays together reveals themes none of the writers
  planned in advance.

  == Setting a book in Typst

  Every essay in the graduation book uses the same typography as the wraparound
  cover: Cormorant Garamond for titles, chapter openings, and running headers,
  paired with Newsreader for long-form prose. Margins mirror across verso and
  recto pages (`0.875 in` on the glued inner gutter, `0.65 in` on the outer
  fore-edge), and text is set in pure K-only black (`cmyk(0%, 0%, 0%, 100%)`) so
  small serifs stay crisp on press.

  #pull-quote[
    A mind is changed by publishing before midnight thirty days in a row. This
    book keeps one essay from each of them.
  ]

  Footnotes#footnote[Footnotes sit at the bottom of the page beneath a short
  rule, separated cleanly from the centered folio.] and inline code like
  `build_cover_pdf.py` render cleanly without disturbing the line rhythm.
]

#essay(
  title: "Second Sample Essay",
  author: "Another Writer",
  blog: "another.substack.com",
  date: "November 2026",
)[
  Each `#essay(...)` call starts cleanly on a new page, updates the running
  header on following recto pages, and registers automatically in the front
  Table of Contents. Pass `recto: true` if you prefer every essay to open on a
  right-hand page (at the cost of occasional blank verso pages).

  == Measuring the spine

  Once all forty-two essays are compiled, read the physical page count from the
  output PDF and pass `--pages <N> --stock kdp-cream` to
  `inkhaven-book/tools/build_cover_pdf.py`. The cover PDF recalculates its spine width
  and full spread dimensions automatically so the cover and interior can never
  drift out of sync.
]
