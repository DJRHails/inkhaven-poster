// Print-ready wraparound book cover template for the Inkhaven Graduation Book.
// Renders back | spine | front with vector typography, embedded fonts, exact trim
// dimensions, full outer bleed, and seamless sepia engravings on flat cream stock.

// Standard print-on-demand paper calipers (inches per interior page).
#let paper-calipers = (
  "kdp-cream": 0.0025,       // Amazon KDP 60# cream (standard trade paperback)
  "kdp-white": 0.002252,     // Amazon KDP 50-61# white
  "ingram-cream": 0.00225,   // IngramSpark 50# cream
  "ingram-white-50": 0.002252, // IngramSpark 50# white
  "ingram-white-70": 0.002347, // IngramSpark 70# white
)

#let spine-width-for(pages, stock: "kdp-cream") = {
  let caliper = paper-calipers.at(stock)
  pages * caliper * 1in
}

#let _diamond-rule(ink-color) = {
  align(center)[
    #box(baseline: 0pt)[
      #stack(
        dir: ltr,
        spacing: 0.10in,
        align(horizon, line(length: 0.86in, stroke: 0.8pt + ink-color)),
        align(horizon, rotate(45deg, reflow: true, rect(width: 0.07in, height: 0.07in, fill: ink-color, stroke: none))),
        align(horizon, line(length: 0.86in, stroke: 0.8pt + ink-color)),
      )
    ]
  ]
}

// Render a single-page wraparound book cover (back | spine | front) sized to
// exact trim + spine + outer bleed.
//
// Coordinates in `front-box` and `back-box` are `(x, y, w, h)` in inches
// relative to the panel's trim origin (matching the 100 CSS px = 1 in convention
// in the design JSON files).
#let wraparound-cover(
  front-art,
  back-art,
  trim-w: 6in,
  trim-h: 9in,
  spine-w: 0.45in,
  bleed: 0.125in,
  paper: rgb("#EEE4CF"),
  ink: rgb("#2A231D"),
  color-mode: "rgb",
  header: "The Inkhaven Residency · III",
  title: "Inkhaven",
  subtitle: "The Graduation Book · Fall 2026",
  back-heading: "On Finishing",
  blurb: "For thirty days, forty-two writers at Lighthaven published a post before every midnight. A mind is changed by that. This book keeps one essay from each of them.",
  spine-top: "III",
  spine-bottom: "MMXXVI",
  front-box: (0.20in, 0.40in, 5.60in, 6.40in),
  back-box: (1.30in, 0.30in, 3.40in, 4.70in),
  guides: false,
) = {
  let paper-fill = if color-mode == "cmyk" { cmyk(0%, 4.2%, 13.0%, 6.7%) } else { paper }
  let ink-fill = if color-mode == "cmyk" { cmyk(0%, 16.7%, 31.0%, 83.5%) } else { ink }

  let full-w = 2 * trim-w + spine-w + 2 * bleed
  let full-h = trim-h + 2 * bleed

  let back-x = bleed
  let spine-x = bleed + trim-w
  let front-x = bleed + trim-w + spine-w

  let (fx, fy, fw, fh) = front-box
  let (bx, by, bw, bh) = back-box

  set page(
    width: full-w,
    height: full-h,
    margin: 0pt,
    fill: paper-fill,
  )

  set text(fill: ink-fill, lang: "en")

  // --- Back cover panel ---
  place(top + left, dx: back-x + bx, dy: bleed + by)[
    #box(width: bw, height: bh)[
      #align(center + horizon)[
        #image(back-art, width: bw, height: bh, fit: "contain")
      ]
    ]
  ]

  place(top + left, dx: back-x, dy: bleed + 5.33in)[
    #box(width: trim-w)[
      #align(center)[
        #text(
          font: "Cormorant Garamond",
          weight: 600,
          size: 13.68pt,
          tracking: 0.34em,
          upper(back-heading),
        )
      ]
    ]
  ]

  place(top + left, dx: back-x, dy: bleed + 5.66in)[
    #box(width: trim-w)[#_diamond-rule(ink-fill)]
  ]

  place(top + left, dx: back-x + 1.15in, dy: bleed + 5.94in)[
    #box(width: trim-w - 2.30in)[
      #set align(center)
      #set par(leading: 0.65em, justify: false)
      #text(
        font: ("Newsreader 16pt", "EB Garamond"),
        weight: 400,
        size: 14.04pt,
        hyphenate: false,
        blurb,
      )
    ]
  ]

  // --- Spine ---
  // Standard US/UK trade paperback orientation: rotated 90 deg clockwise so the
  // title reads left-to-right when the book lies face-up on a table.
  // No printed fold rules in press mode (binding drift +/-0.0625in makes printed
  // hinge lines land visibly off-crease).
  place(top + left, dx: spine-x, dy: bleed + 0.28in)[
    #box(width: spine-w)[
      #align(center)[
        #rotate(90deg, reflow: true)[
          #text(
            font: "Cormorant Garamond",
            weight: 500,
            size: 11.52pt,
            spine-top,
          )
        ]
      ]
    ]
  ]

  place(top + left, dx: spine-x, dy: bleed)[
    #box(width: spine-w, height: trim-h)[
      #align(center + horizon)[
        #rotate(90deg, reflow: true)[
          #text(
            font: "Cormorant Garamond",
            weight: 500,
            size: 15.12pt,
            tracking: 0.42em,
            upper(title),
          )
        ]
      ]
    ]
  ]

  place(top + left, dx: spine-x, dy: bleed)[
    #box(width: spine-w, height: trim-h - 0.28in)[
      #align(center + bottom)[
        #rotate(90deg, reflow: true)[
          #text(
            font: "Cormorant Garamond",
            weight: 500,
            size: 10.8pt,
            tracking: 0.08em,
            spine-bottom,
          )
        ]
      ]
    ]
  ]

  // --- Front cover panel ---
  place(top + left, dx: front-x + fx, dy: bleed + fy)[
    #box(width: fw, height: fh)[
      #align(center + horizon)[
        #image(front-art, width: fw, height: fh, fit: "contain")
      ]
    ]
  ]

  place(top + left, dx: front-x, dy: bleed + 0.28in)[
    #box(width: trim-w)[
      #align(center)[
        #text(
          font: "Cormorant Garamond",
          weight: 600,
          size: 10.8pt,
          tracking: 0.36em,
          upper(header),
        )
      ]
    ]
  ]

  place(top + left, dx: front-x, dy: bleed + 6.84in)[
    #box(width: trim-w)[
      #align(center)[
        #text(
          font: "Cormorant Garamond",
          weight: 400,
          size: 54.72pt,
          tracking: 0.16em,
          upper(title),
        )
      ]
    ]
  ]

  place(top + left, dx: front-x, dy: bleed + 7.74in)[
    #box(width: trim-w)[#_diamond-rule(ink-fill)]
  ]

  place(top + left, dx: front-x, dy: bleed + 8.00in)[
    #box(width: trim-w)[
      #align(center)[
        #text(
          font: ("Newsreader 16pt", "EB Garamond"),
          style: "italic",
          weight: 400,
          size: 17.28pt,
          subtitle,
        )
      ]
    ]
  ]

  // --- Optional proof overlay (trim, spine folds, safe margins) ---
  if guides {
    let trim-stroke = 0.5pt + rgb("#c62828")
    let fold-stroke = (paint: rgb("#1565c0"), thickness: 0.5pt, dash: "dashed")
    let safe-stroke = (paint: rgb("#2e7d32"), thickness: 0.4pt, dash: "dotted")
    let safe = 0.25in
    let spine-safe = 0.0625in

    // Trim box
    place(top + left, dx: bleed, dy: bleed)[
      #rect(width: 2 * trim-w + spine-w, height: trim-h, stroke: trim-stroke, fill: none)
    ]
    // Spine fold lines
    place(top + left, dx: spine-x, dy: 0pt)[
      #line(start: (0pt, 0pt), end: (0pt, full-h), stroke: fold-stroke)
    ]
    place(top + left, dx: front-x, dy: 0pt)[
      #line(start: (0pt, 0pt), end: (0pt, full-h), stroke: fold-stroke)
    ]
    // Back & front safe zones (0.25 in inside trim)
    place(top + left, dx: back-x + safe, dy: bleed + safe)[
      #rect(width: trim-w - 2 * safe, height: trim-h - 2 * safe, stroke: safe-stroke, fill: none)
    ]
    place(top + left, dx: front-x + safe, dy: bleed + safe)[
      #rect(width: trim-w - 2 * safe, height: trim-h - 2 * safe, stroke: safe-stroke, fill: none)
    ]
    // Spine safe zone (0.0625 in inside fold)
    if spine-w > 2 * spine-safe {
      place(top + left, dx: spine-x + spine-safe, dy: bleed + safe)[
        #rect(width: spine-w - 2 * spine-safe, height: trim-h - 2 * safe, stroke: safe-stroke, fill: none)
      ]
    }
    // Spec readout tucked into top bleed
    place(top + left, dx: bleed + 0.1in, dy: 2pt)[
      #text(size: 5.5pt, fill: rgb("#c62828"))[
        PROOF ONLY (guides=true) · Trim #(calc.round(trim-w / 1in, digits: 3))×#(calc.round(trim-h / 1in, digits: 3)) in · Spine #(calc.round(spine-w / 1in, digits: 4)) in · Bleed #(calc.round(bleed / 1in, digits: 3)) in · Full PDF #(calc.round(full-w / 1in, digits: 4))×#(calc.round(full-h / 1in, digits: 3)) in · Red=trim, Blue=spine fold, Green=safe zone
      ]
    ]
  }
}

// Standalone CLI entry point: reads JSON parameters passed via `--input cfg=...`.
#if "cfg" in sys.inputs {
  let cfg = json(bytes(sys.inputs.cfg))
  wraparound-cover(
    cfg.front_art,
    cfg.back_art,
    trim-w: cfg.trim_w_in * 1in,
    trim-h: cfg.trim_h_in * 1in,
    spine-w: cfg.spine_w_in * 1in,
    bleed: cfg.bleed_in * 1in,
    paper: rgb(cfg.paper),
    ink: rgb(cfg.ink),
    color-mode: cfg.color_mode,
    header: cfg.header,
    title: cfg.title,
    subtitle: cfg.subtitle,
    back-heading: cfg.back_heading,
    blurb: cfg.blurb,
    spine-top: cfg.spine_top,
    spine-bottom: cfg.spine_bottom,
    front-box: cfg.front_box_in.map(v => v * 1in),
    back-box: cfg.back_box_in.map(v => v * 1in),
    guides: cfg.guides,
  )
}
