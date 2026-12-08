// Print-ready 6x9 in trade paperback interior template for the Inkhaven Graduation Book.
// Pairs with `inkhaven-book/cover.typ` (same Cormorant Garamond + Newsreader typography and
// diamond-rule ornament) and uses K-only black ink, mirrored inside/outside margins,
// running headers, automatic Table of Contents, and essay chapter openings.

#let _k-black = cmyk(0%, 0%, 0%, 100%)
#let _k-muted = cmyk(0%, 0%, 0%, 62%)
#let _k-rule = cmyk(0%, 0%, 0%, 35%)
#let _k-code-bg = cmyk(0%, 0%, 0%, 5%)

#let _current-essay = state("inkhaven-essay", (title: "", author: ""))

#let diamond-rule(width: 0.7in, stroke-color: _k-black) = {
  align(center)[
    #box(baseline: 0pt)[
      #stack(
        dir: ltr,
        spacing: 0.08in,
        align(horizon, line(length: width, stroke: 0.5pt + stroke-color)),
        align(horizon, rotate(45deg, reflow: true, rect(width: 0.055in, height: 0.055in, fill: stroke-color, stroke: none))),
        align(horizon, line(length: width, stroke: 0.5pt + stroke-color)),
      )
    ]
  ]
}

#let pull-quote(body) = {
  block(
    above: 1.1em,
    below: 1.1em,
    inset: (left: 1.6em, right: 1.2em, top: 0.2em, bottom: 0.2em),
    stroke: (left: 1pt + _k-rule),
  )[
    #set text(style: "italic", size: 10.5pt, fill: _k-black)
    #set par(leading: 0.65em, first-line-indent: 0pt)
    #body
  ]
}

#let _make-toc() = {
  pagebreak(to: "odd", weak: true)
  v(0.6in)
  align(center)[
    #text(font: "Cormorant Garamond", weight: 600, size: 12pt, tracking: 0.34em, upper[Contents])
  ]
  v(0.12in)
  diamond-rule(width: 0.55in)
  v(0.3in)

  context {
    let entries = query(selector(heading.where(level: 1)))
    set text(font: ("Newsreader 16pt", "EB Garamond"), size: 9.5pt)
    for entry in entries {
      let loc = entry.location()
      let pg = counter(page).at(loc).first()
      let meta = _current-essay.at(loc)
      block(above: 0.35em, below: 0.35em, breakable: false)[
        #grid(
          columns: (1fr, auto),
          column-gutter: 1em,
          align: (left + bottom, right + bottom),
          [
            #text(weight: 500)[#entry.body]
            #if meta.author != "" [
              #h(0.5em)
              #text(style: "italic", fill: _k-muted, size: 9pt)[— #meta.author]
            ]
          ],
          [#text(fill: _k-muted)[#pg]],
        )
      ]
    }
  }
}

// Start a resident's essay as a chapter in the graduation book.
// Set `recto: true` to force every essay to begin on an odd (right-hand) page.
#let essay(
  title: "",
  author: "",
  blog: none,
  date: none,
  recto: false,
  body,
) = {
  if recto {
    pagebreak(to: "odd", weak: true)
  } else {
    pagebreak(weak: true)
  }

  _current-essay.update((title: title, author: author))

  v(0.45in)
  align(center)[
    #block(breakable: false)[
      #text(
        font: "Cormorant Garamond",
        weight: 600,
        size: 9pt,
        tracking: 0.28em,
        fill: _k-muted,
        upper(author),
      )
      #v(0.14in)
      // Level-1 heading drives the Table of Contents cleanly.
      #show heading.where(level: 1): it => block(above: 0pt, below: 0pt)[
        #set text(
          font: "Cormorant Garamond",
          weight: 500,
          size: 22pt,
          hyphenate: false,
        )
        #set par(leading: 0.22em, justify: false)
        #it.body
      ]
      #heading(level: 1, outlined: true)[#title]
      #if blog != none or date != none [
        #v(0.16in)
        #text(
          font: ("Newsreader 16pt", "EB Garamond"),
          style: "italic",
          size: 9.5pt,
          fill: _k-muted,
        )[#if blog != none [#blog]#if blog != none and date != none [ · ]#if date != none [#date]]
      ]
      #v(0.2in)
      #diamond-rule(width: 0.55in, stroke-color: _k-rule)
    ]
  ]
  v(0.3in)

  body
}

#let graduation-book(
  body,
  title: "Inkhaven",
  series: "The Inkhaven Residency · III",
  subtitle: "The Graduation Book · Fall 2026",
  imprint: "Lighthaven · Berkeley, California",
  colophon: "Set in Cormorant Garamond and Newsreader with Typst. Printed on 60# cream trade stock.",
  trim-w: 6in,
  trim-h: 9in,
  font-size: 10.2pt,
  pad-to-multiple: 2, // 2 for KDP/IngramSpark; 4 for offset signature multiples
) = {
  set document(title: title + " — " + subtitle)

  set text(
    font: ("Newsreader 16pt", "EB Garamond"),
    size: font-size,
    fill: _k-black,
    lang: "en",
    hyphenate: true,
    costs: (widow: 100%, orphan: 100%),
  )

  set par(
    justify: true,
    leading: 0.68em,
    spacing: 0.65em,
    first-line-indent: 1.25em,
  )

  // Section headings inside essays (levels 2 & 3).
  show heading.where(level: 2): it => {
    v(1.2em, weak: true)
    block(breakable: false, sticky: true, below: 0.75em)[
      #text(
        font: "Cormorant Garamond",
        weight: 600,
        size: 13.5pt,
        hyphenate: false,
        it.body,
      )
    ]
  }
  show heading.where(level: 3): it => {
    v(0.85em, weak: true)
    block(breakable: false, sticky: true, below: 0.4em)[
      #text(
        font: ("Newsreader 16pt", "EB Garamond"),
        style: "italic",
        weight: 500,
        size: 10.5pt,
        hyphenate: false,
        it.body,
      )
    ]
  }

  // Footnotes and code blocks adapted for monochrome print.
  set footnote.entry(
    separator: line(length: 1.2in, stroke: 0.4pt + _k-rule),
    gap: 0.4em,
  )
  show raw.where(block: true): it => block(
    width: 100%,
    fill: _k-code-bg,
    stroke: 0.4pt + _k-rule,
    inset: (x: 0.7em, y: 0.55em),
    radius: 2pt,
    breakable: true,
    text(size: 8.2pt, font: "DejaVu Sans Mono", it),
  )
  show raw.where(block: false): it => box(
    fill: _k-code-bg,
    inset: (x: 0.2em, y: 0.08em),
    outset: (y: 0.1em),
    radius: 1.5pt,
    text(size: 8.5pt, font: "DejaVu Sans Mono", it),
  )

  // Front matter (unnumbered pages).
  set page(
    width: trim-w,
    height: trim-h,
    margin: (inside: 0.875in, outside: 0.65in, top: 0.8in, bottom: 0.85in),
    header: none,
    footer: none,
  )

  // Page 1: Half-title (recto)
  v(2.6in)
  align(center)[
    #text(font: "Cormorant Garamond", weight: 400, size: 28pt, tracking: 0.16em, upper(title))
  ]

  // Page 2: Blank verso
  pagebreak()
  []

  // Page 3: Full title page (recto)
  pagebreak()
  v(0.9in)
  align(center)[
    #text(font: "Cormorant Garamond", weight: 600, size: 10pt, tracking: 0.34em, upper(series))
    #v(1.2in)
    #text(font: "Cormorant Garamond", weight: 400, size: 42pt, tracking: 0.16em, upper(title))
    #v(0.24in)
    #diamond-rule(width: 0.75in)
    #v(0.22in)
    #text(font: ("Newsreader 16pt", "EB Garamond"), style: "italic", size: 14pt, subtitle)
  ]
  v(1fr)
  align(center)[
    #text(font: "Cormorant Garamond", weight: 500, size: 10pt, tracking: 0.22em, fill: _k-muted, upper(imprint))
  ]
  v(0.35in)

  // Page 4: Copyright / Colophon (verso)
  pagebreak()
  v(1fr)
  {
    set text(size: 8.5pt, fill: _k-muted)
    set par(first-line-indent: 0pt, leading: 0.65em, justify: false)
    [
      #strong[#title: #subtitle]\
      #series

      Each essay remains the copyright of its author. First printing, Fall 2026.

      #colophon
    ]
  }
  v(0.3in)

  // Table of Contents (recto)
  _make-toc()

  // Main body: Arabic page numbers starting at 1 on the first essay's recto,
  // mirrored running headers (suppressed on essay opening pages).
  pagebreak(to: "odd")
  counter(page).update(1)

  set page(
    width: trim-w,
    height: trim-h,
    margin: (inside: 0.875in, outside: 0.65in, top: 0.85in, bottom: 0.85in),
    header-ascent: 0.28in,
    footer-descent: 0.32in,
    header: context {
      let pg = here().page()
      // Suppress running headers on essay opening pages (any page with a level-1 heading).
      let is-opening = query(selector(heading.where(level: 1))).any(
        h => h.location().page() == pg,
      )
      if is-opening { return }
      let meta = _current-essay.get()
      set text(font: "Cormorant Garamond", size: 8.5pt, tracking: 0.22em, fill: _k-muted)
      if calc.odd(pg) {
        align(right, upper(meta.title))
      } else {
        align(left, upper(title))
      }
    },
    footer: context {
      let pg-num = counter(page).display("1")
      set text(font: ("Newsreader 16pt", "EB Garamond"), size: 9pt, fill: _k-muted)
      align(center, pg-num)
    },
  )

  body

  // Optional trailing blank pages so total physical page count matches printer
  // requirements (even for KDP/IngramSpark; multiple of 4 for offset signatures).
  [#metadata("content-end") <book-content-end>]
  context {
    let end-loc = query(<book-content-end>).first().location()
    let total = end-loc.page()
    let rem = calc.rem(total, pad-to-multiple)
    if rem != 0 {
      for _ in range(pad-to-multiple - rem) {
        page(header: none, footer: none)[]
      }
    }
  }
}
