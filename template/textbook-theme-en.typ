// ============================================================================
// Foundations of AI — High-School AI Literacy Textbook (English Edition)
// English Typst Layout Engine (Rational Blue Theme · A4 · Self-Contained Vol. 2)
// ============================================================================

#let c-gold       = rgb("#8C5E22")
#let c-gold-mid   = rgb("#B6843E")
#let c-gold-light = rgb("#D9C096")
#let c-sci-blue   = rgb("#2C6485")
#let c-sci-light  = rgb("#A9C4D6")
#let c-card-bg    = rgb("#F9F4E8")
#let c-card-bar   = rgb("#C49D5A")
#let c-tbl-hdr    = rgb("#ECE2CD")
#let c-tbl-alt    = rgb("#FAF7F0")
#let c-tbl-line   = rgb("#B89F76")
#let c-paper      = rgb("#FFFDF9")
#let c-text       = rgb("#23211F")
#let c-muted      = rgb("#6B645B")

// Font fallback chains (verified on Windows host; CJK fallback preserves Chapter 1 UTF-8 tokenization examples)
#let f-serif   = ("Libertinus Serif", "Georgia", "Times New Roman", "SimSun")
#let f-display = ("Libertinus Serif", "Georgia", "SimSun")
#let f-sans    = ("Segoe UI", "Microsoft YaHei", "SimHei")
#let f-kai     = ("Libertinus Serif", "Georgia", "SimSun")
#let f-mono    = ("Consolas", "SimSun")

#let current-chapter = state("current-chapter", "")
#let book-vol-label  = state("book-vol-label", "Volume 2 · Self-Contained Mathematical Edition")
#let show-footer     = state("show-footer", false)
#let book-accent     = state("book-accent", rgb("#2C6485"))

#let accent-tint(acc) = if acc == rgb("#4A6B88") or acc == rgb("#2C6485") {
  rgb("#EEF4F8")
} else {
  rgb("#F8F2E4")
}

#let accent-border(acc) = if acc == rgb("#4A6B88") or acc == rgb("#2C6485") {
  rgb("#A7C2D4")
} else {
  rgb("#D7BE92")
}

// ============================================================================
// Main Document Page Setup: ISO A4 + Double-Sided Running Headers & Outer Page Numbers
// ============================================================================
#let renjiao-book(accent: rgb("#2C6485"), vol-name: "Volume 2 · Self-Contained Mathematical Edition", body) = {
  let real-acc = if accent == rgb("#4A6B88") { c-sci-blue } else { accent }
  book-accent.update(real-acc)
  book-vol-label.update(vol-name)

  set page(
    paper: "a4",
    margin: (top: 25.5mm, bottom: 23.5mm, left: 26mm, right: 26mm),
    fill: c-paper,
    header: context {
      if show-footer.get() {
        let pg = counter(page).get().first()
        let ch = current-chapter.get()
        let acc = book-accent.get()
        set text(font: f-serif, size: 8.8pt, style: "italic", fill: c-muted)
        block(below: 0pt)[
          #if calc.rem(pg, 2) == 0 {
            grid(
              columns: (auto, 1fr),
              [Foundations of AI · #book-vol-label.get()],
              [],
            )
          } else {
            grid(
              columns: (1fr, auto),
              [],
              [#ch],
            )
          }
          #v(3pt)
          #line(length: 100%, stroke: 0.45pt + accent-border(acc))
        ]
      }
    },
    footer: context {
      if show-footer.get() {
        let pg = counter(page).get().first()
        let acc = book-accent.get()
        set text(font: f-serif, size: 9.8pt, fill: c-text)
        if calc.rem(pg, 2) == 0 {
          align(left)[
            #box(width: 6pt, height: 6pt, fill: acc, baseline: -0.5pt)
            #h(5pt)
            #text(weight: "bold")[#pg]
          ]
        } else {
          align(right)[
            #text(weight: "bold")[#pg]
            #h(5pt)
            #box(width: 6pt, height: 6pt, fill: acc, baseline: -0.5pt)
          ]
        }
      }
    },
  )

  set text(
    font: f-serif,
    size: 11.1pt,
    fill: c-text,
    lang: "en",
    region: "us",
    hyphenate: true,
  )

  show raw: set text(
    font: f-mono,
    size: 0.85em,
  )
  show math.equation.where(block: true): set block(above: 1.08em, below: 1.08em)

  set list(tight: false, spacing: 0.96em, body-indent: 0.45em, indent: 0.2em)
  set enum(tight: false, spacing: 0.96em, body-indent: 0.45em, indent: 0.2em)

  set par(
    leading: 0.82em,
    justify: true,
    spacing: 1.12em,
  )

  body
}

// Flush-left English textbook paragraph with balanced vertical rhythm
#let p(body) = block(width: 100%, above: 1.12em, below: 1.12em)[#body]

// Pure SVG graphic column badge (supports both English and legacy Chinese keys)
#let col-badge(glyph, color: none) = context {
  let c = if color != none { color } else { book-accent.get() }
  let is-blue = (c == rgb("#2C6485") or c == rgb("#4A6B88"))
  let icon = if glyph in ("Q", "Question", "Think") {
    "question"
  } else if glyph in ("F", "Focus") {
    "focus"
  } else if glyph in ("R", "T", "Rule", "Thm", "Tip", "M", "Tbl") {
    "rule"
  } else if glyph in ("Lab", "Exp") {
    "experiment"
  } else if glyph in ("W", "Walk", "Sci") {
    "science"
  } else if glyph in ("S", "Sum", "Summary") {
    "summary"
  } else if glyph in ("Ex", "Ans", "Practice") {
    "practice"
  } else {
    "note"
  }
  let sub = if is-blue { "blue/" } else { "" }
  box(
    height: 0.85em,
    baseline: 0.14em,
    align(horizon, image("../assets/diagrams/column-guide/" + sub + icon + ".svg", width: 13.5pt, height: 13.5pt, fit: "contain")),
  )
}

// ============================================================================
// 1. Cover, Inner Title Page & English Colophon (with Question #0)
// ============================================================================
#let book-cover(
  series: "HIGH-SCHOOL AI LITERACY TEXTBOOK",
  edition-tag: "Self-Contained Mathematical Edition",
  title: [Foundations\ of AI],
  seal: none,
  subtitle: "First-Principles Math · Bounds · Ethics",
  tagline: "From token geometry and the quadratic attention wall to least-privilege agent sandboxes—explaining modern AI strictly with high-school math. No prior reading of Volume 1 required.",
  level: "CORE SERIES",
  volume: "VOLUME 2",
  banner-color: rgb("#3B789E"),
  sub-band-color: rgb("#23506D"),
  editors: "Edited by the Foundations of AI Editorial Team · Lead Author: Jiankun Gao",
  cover-img: none,
) = {
  let is-blue = (banner-color == rgb("#3B789E") or sub-band-color == rgb("#23506D") or volume == "VOLUME 2")
  let motif-color = if is-blue { rgb("#2C6485").transparentize(82%) } else { rgb("#8C5E22").transparentize(82%) }
  let motif-soft  = if is-blue { rgb("#2C6485").transparentize(89%) } else { rgb("#8C5E22").transparentize(89%) }
  let frame-color = if is-blue { rgb("#2C6485").transparentize(58%) } else { rgb("#8C5E22").transparentize(58%) }

  page(margin: 0pt, header: none, footer: none, fill: rgb("#FFFDF6"))[
    // Classic textbook double border + faint mathematical vector motif
    #place(top + left, dx: 7.5mm, dy: 8.5mm)[
      #rect(width: 195mm, height: 271mm, stroke: 0.55pt + frame-color, radius: 1.5pt)
    ]
    #place(top + left, dx: 9mm, dy: 10mm)[
      #rect(width: 192mm, height: 268mm, stroke: 0.28pt + motif-color, radius: 1pt)
    ]

    #if is-blue [
      #place(top + left, dx: 18mm, dy: 92mm)[
        #line(length: 174mm, stroke: 0.6pt + motif-soft)
      ]
      #place(top + left, dx: 105mm, dy: 68mm)[
        #line(start: (0pt, 0pt), end: (0pt, 96mm), stroke: 0.6pt + motif-soft)
      ]
      #place(top + left, dx: 132mm, dy: 52mm)[
        #circle(radius: 34mm, stroke: (paint: motif-color, thickness: 0.75pt, dash: "dashed"))
      ]
      #place(top + left, dx: 146mm, dy: 66mm)[
        #circle(radius: 20mm, stroke: 0.5pt + motif-soft)
      ]
      #place(top + left, dx: 166mm, dy: 86mm)[
        #line(start: (0pt, 0pt), end: (-22mm, -26mm), stroke: 0.8pt + motif-color)
        #line(start: (0pt, 0pt), end: (-30mm, 14mm), stroke: 0.8pt + motif-color)
        #line(start: (-22mm, -26mm), end: (-30mm, 14mm), stroke: (paint: frame-color, thickness: 0.65pt, dash: "dotted"))
      ]
    ]

    // Top accent bar
    #rect(width: 210mm, height: 4.5mm, fill: sub-band-color)

    #grid(
      columns: (122mm, 88mm),
      // Top-left: series badge + self-contained pill + subtitle + tagline
      box(
        width: 122mm,
        height: 102mm,
        inset: (top: 9.5mm, left: 18mm, right: 8mm),
      )[
        #box(
          stroke: 0.75pt + sub-band-color,
          radius: 1.5pt,
          fill: white,
          inset: (x: 7pt, y: 4.5pt),
        )[
          #grid(
            columns: (auto, auto),
            column-gutter: 6pt,
            align: horizon,
            box(width: 13pt, height: 11pt, fill: sub-band-color, radius: 1.5pt)[
              #align(center + horizon, text(font: f-sans, size: 6.8pt, fill: white, weight: "bold")[AI])
            ],
            [
              #text(font: f-sans, size: 8.8pt, fill: rgb("#1E1E1E"), weight: "bold", tracking: 0.5pt)[#series]
            ],
          )
        ]
        #v(2.5mm)
        #box(
          fill: rgb("#EEF4F8"),
          stroke: none,
          radius: 2pt,
          inset: (x: 6.5pt, y: 2.8pt),
        )[
          #text(font: f-sans, size: 7.8pt, fill: sub-band-color, weight: "bold", tracking: 0.4pt, hyphenate: false)[#edition-tag]
        ]

        #v(4.5mm)
        #text(font: f-sans, size: 7.8pt, fill: sub-band-color, tracking: 1.3pt, hyphenate: false)[ARTIFICIAL INTELLIGENCE · 20 QUANTITATIVE BOUNDS]
        #v(2.0mm)
        #text(font: f-display, size: 15.0pt, fill: rgb("#231F1A"), weight: "bold", hyphenate: false)[#subtitle]
        #v(2.5mm)
        #line(length: 82mm, stroke: 0.65pt + banner-color)
        #v(2.5mm)
        #set text(font: f-serif, size: 9.4pt, fill: rgb("#4E453B"), hyphenate: false)
        #set par(leading: 0.70em, justify: false)
        #tagline
      ],

      // Top-right: title placard
      box(
        width: 88mm,
        height: 102mm,
        inset: (top: 0mm, left: 6mm, right: 16mm),
      )[
        #box(
          width: 68mm,
          fill: banner-color,
          inset: (top: 8.5mm, bottom: 5.5mm, x: 4.5mm),
          radius: (bottom: 3pt),
        )[
          #box(
            width: 100%,
            fill: white,
            inset: (top: 6mm, bottom: 5.5mm, x: 3.5mm),
          )[
            #align(center)[
              #set par(leading: 0.56em, justify: false)
              #text(font: f-display, size: 20.5pt, weight: "bold", fill: rgb("#161616"), tracking: 0.3pt, hyphenate: false)[#title]
              #if seal != none and seal != "" [
                #v(1.8mm)
                #text(font: f-serif, size: 10.5pt, fill: sub-band-color, weight: "bold")[#seal]
                #v(2.6mm)
              ] else [
                #v(2.6mm)
              ]
              #line(length: 36mm, stroke: 0.6pt + banner-color)
              #v(2.8mm)
              #text(font: f-sans, size: 9.8pt, fill: rgb("#333333"), tracking: 1.6pt, weight: "bold")[#level]
            ]
          ]
          #v(3.2mm)
          #align(center)[
            #text(font: f-sans, size: 13.0pt, fill: white, weight: "bold", tracking: 1.6pt)[#volume]
          ]
        ]
      ]
    )

    // Center-bottom cover artwork
    #place(bottom + center, dy: -17mm)[
      #if cover-img != none {
        box(width: 204mm, height: 178mm, clip: true)[
          #image(cover-img, width: 204mm, height: 178mm, fit: "contain")
        ]
      }
    ]

    // Bottom attribution bar
    #place(bottom + left)[
      #box(
        width: 210mm,
        height: 14mm,
        fill: sub-band-color,
        inset: (x: 16mm, y: 3.5mm),
      )[
        #set text(font: f-sans, size: 8.8pt, fill: white)
        #align(horizon)[
          #grid(
            columns: (1fr, auto),
            [#editors],
            text(size: 8.6pt, fill: rgb("#F4EFE6"))[Open-Source AI Literacy Initiative · 2026],
          )
        ]
      ]
    ]
  ]
}

#let inner-title-page(
  series: "HIGH-SCHOOL AI LITERACY TEXTBOOK (EXPERIMENTAL EDITION)",
  title: "Foundations of AI",
  seal: none,
  level: "SELF-CONTAINED MATHEMATICAL EDITION",
  volume: "VOLUME 2",
  editors: "Edited by Jiankun Gao & the Foundations of AI Editorial Team",
) = {
  page(margin: 0pt, header: none, footer: none, fill: white)[
    #pad(top: 22mm, left: 24mm, right: 24mm)[
      #box(stroke: 0.65pt + rgb("#444444"), inset: (x: 7pt, y: 4pt))[
        #text(font: f-sans, size: 9.2pt, fill: rgb("#222222"), tracking: 0.6pt)[#series]
      ]
      #v(34mm)
      #align(center)[
        #text(font: f-display, size: 32pt, weight: "bold", tracking: 1.0pt, fill: rgb("#141414"), hyphenate: false)[#title]
        #if seal != none and seal != "" [
          #v(2.5mm)
          #text(font: f-serif, size: 13pt, fill: c-sci-blue, weight: "bold")[#seal]
          #v(10mm)
        ] else [
          #v(10mm)
        ]
        #line(length: 76mm, stroke: 0.8pt + rgb("#333333"))
        #v(4mm)
        #text(font: f-sans, size: 12.5pt, fill: rgb("#222222"), tracking: 1.2pt, weight: "bold")[#volume]
        #v(2.5mm)
        #text(font: f-sans, size: 10.2pt, fill: c-sci-blue, tracking: 0.8pt)[#level]
        #v(4mm)
        #line(length: 76mm, stroke: 0.4pt + rgb("#777777"))
      ]
    ]
    #place(bottom + center, dy: -26mm)[
      #align(center)[
        #set text(font: f-serif, size: 10.4pt, fill: rgb("#222222"))
        #editors \
        #v(4mm)
        #text(font: f-sans, size: 10pt, tracking: 1pt)[Open-Source AI Literacy Initiative] \
        #v(2mm)
        #text(size: 9.2pt, fill: rgb("#555555"))[First English Edition (v1.1.0) · December 2026]
      ]
    ]
  ]
}

#let copyright-page(
  volume: "Volume 2",
  focus-note: "Underlying LLM computation mechanisms, 11 numbered micro-theorems, 9 engineering criteria, and human-AI governance bounds (Self-Contained Mathematical Edition).",
) = {
  page(header: none, footer: none)[
    #v(4mm)
    #text(font: f-sans, size: 11pt, fill: c-sci-blue, weight: "bold", tracking: 0.4pt)[COLOPHON & EDITORIAL TRANSPARENCY]
    #v(2mm)
    #line(length: 100%, stroke: 0.8pt + c-sci-light)
    #v(4mm)

    #set text(size: 9.2pt, fill: rgb("#2B2B2B"), hyphenate: false)
    #set par(leading: 0.86em, justify: false)
    #grid(
      columns: (46mm, 1fr),
      row-gutter: 9.5pt,
      text(font: f-sans, weight: "bold")[Lead Author & Editor:], [Jiankun Gao (`@aporiafox`) — curriculum design, proofs, worked solutions, and final editorial sign-off],
      text(font: f-sans, weight: "bold")[Editorial Group:], [Foundations of AI Open Textbook Team (adapted from *AI-Xue*, Vol. 2)],
      text(font: f-sans, weight: "bold")[Editorial Transparency:], [External LLMs (including Gemini, Claude, ChatGPT/Codex, DeepSeek, Kimi, Qwen, and GLM) were used solely for non-authorial consistency cross-checks, plotting drafts, and copy-editing; they are not authors or independent peer reviewers.],
      text(font: f-sans, weight: "bold")[Volume Scope:], [#focus-note],
      text(font: f-sans, weight: "bold")[Visuals & Diagrams:], [Unified charcoal-pastel chibi guide set & 26 reproducible first-principles technical plots],
    )

    #v(10mm)
    // Cataloging / Colophon Data Box with Question #0
    #box(
      width: 100%,
      stroke: 0.55pt + c-sci-light,
      radius: 2pt,
      inset: (x: 11pt, y: 10pt),
    )[
      #set text(size: 8.6pt, fill: rgb("#333333"))
      #set par(leading: 0.84em, spacing: 0.85em, justify: false)
      #text(font: f-sans, weight: "bold")[Cataloging Reference & Thought Experiment] \
      Foundations of AI. #volume: Self-Contained Mathematical Edition / Lead Author & Editor: Jiankun Gao. — 1st English Edition. — December 2026. \
      Subject: Artificial Intelligence — High-School STEM Literacy — First-Principles Mathematical Bounds \
      #v(3pt)
      #text(fill: c-sci-blue, weight: "bold")[Question \#0 (pedagogical thought experiment, not legal advice):]
      #text(fill: c-muted)[ Under current copyright doctrine, can the external AI tools disclosed above be registered as legal co-authors of this textbook? Revisit this question using the human-control framework in Section 8.3 once you finish the book.]
    ]

    #v(1fr)
    #line(length: 100%, stroke: 0.6pt + rgb("#999999"))
    #v(4mm)
    #set text(size: 8.6pt, fill: rgb("#333333"))
    #set par(leading: 0.82em, justify: false)
    #grid(
      columns: (1fr, 1fr),
      column-gutter: 14pt,
      row-gutter: 6.5pt,
      [Series: #strong[Foundations of AI] (`AI-Xue`) — #volume], [Trim Size: 210 mm × 297 mm (ISO A4)],
      [Repository: `https://github.com/aporiafox/AI-Xue`], [Edition: 1st English Edition (v1.1.0, December 2026)],
      [Character Attribution: Creator ZipZipPipe (Big AI & Little AIs series) & the `ai-chan-sheets` community], [Dual License: Textbook text & artwork under CC BY-NC-SA 4.0 (free non-commercial sharing & classroom printing; attribution required); Typst theme & plotting scripts under MIT License],
    )
    #v(4mm)
    #line(length: 100%, stroke: 0.6pt + rgb("#999999"))
    #v(4mm)
    #text(size: 8.4pt, fill: c-muted)[Copyright © 2026 Jiankun Gao. All curriculum design, mathematical derivations, prose edits, and final sign-off are authored by and remain the sole responsibility of the human lead author. Redistribution must retain this notice and license terms.]
  ]
}

// ============================================================================
// 2. Dynamic Page-Number TOC System
// ============================================================================
#let pg-at(lbl) = context {
  let locs = query(lbl)
  if locs.len() > 0 {
    str(counter(page).at(locs.first().location()).first())
  } else {
    "—"
  }
}

#let toc-dots() = box(
  width: 1fr,
  inset: (x: 4pt),
  repeat(text(fill: rgb("#9E9589"), size: 8.5pt)[#h(1.8pt).#h(1.8pt)]),
)

#let renjiao-toc-banner(title: "CONTENTS", subtitle: none) = context {
  let acc = book-accent.get()
  block(width: 100%, breakable: false, below: 8pt)[
    #align(center)[
      #text(font: f-display, size: 19pt, weight: "bold", fill: rgb("#1A1A1A"), tracking: 2pt)[#title]
      #if subtitle != none [
        #v(2pt)
        #text(font: f-serif, size: 9pt, style: "italic", fill: c-muted)[#subtitle]
      ]
    ]
    #v(4pt)
    #line(length: 100%, stroke: 1.5pt + acc)
    #v(-2.2pt)
    #line(length: 100%, stroke: 0.45pt + acc)
  ]
}

#let toc-front-row(label-text, lbl) = context {
  let acc = book-accent.get()
  block(width: 100%, above: 4pt, below: 5pt)[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: bottom,
      [#text(font: f-sans, size: 9.8pt, fill: acc, weight: "bold", hyphenate: false)[#label-text] #toc-dots()],
      text(font: f-serif, size: 9.8pt, fill: acc, weight: "bold")[#pg-at(lbl)],
    )
  ]
}

#let toc-chapter(ch-num, ch-title, lbl, items: ()) = context {
  let acc = book-accent.get()
  block(width: 100%, breakable: false, above: 7.5pt, below: 5.5pt)[
    #box(
      width: 100%,
      fill: accent-tint(acc),
      radius: 2pt,
      inset: (x: 7pt, y: 4pt),
      stroke: (left: 2.8pt + acc),
    )[
      #grid(
        columns: (auto, 1fr, auto),
        column-gutter: 6pt,
        align: horizon,
        box(
          fill: acc,
          radius: 2pt,
          inset: (x: 5pt, y: 1.8pt),
        )[
          #text(font: f-sans, size: 8.6pt, fill: white, weight: "bold")[#ch-num]
        ],
        text(font: f-sans, size: 9.8pt, fill: rgb("#1C1A18"), weight: "bold", hyphenate: false)[#ch-title],
        text(font: f-serif, size: 9.8pt, fill: acc, weight: "bold")[#pg-at(lbl)],
      )
    ]
    #v(4pt)
    #set text(hyphenate: false)
    #set par(leading: 0.66em, justify: false)
    #for item in items [
      #let kind = item.at(0)
      #let txt  = item.at(1)
      #let slbl = item.at(2)
      #if kind == "sec" [
        #pad(left: 12pt, right: 2pt)[
          #block(spacing: 5.0pt)[
            #grid(
              columns: (auto, 1fr, auto),
              align: bottom,
              text(font: f-serif, size: 9.3pt, fill: c-text)[#txt],
              toc-dots(),
              text(font: f-serif, size: 9.3pt, fill: c-text)[#pg-at(slbl)],
            )
          ]
        ]
      ] else [
        #pad(left: 20pt, right: 2pt)[
          #block(spacing: 4pt)[
            #grid(
              columns: (auto, 1fr, auto),
              align: bottom,
              [
                #box(
                  height: 0.72em,
                  baseline: -0.05em,
                  align(
                    horizon,
                    box(
                      stroke: 0.55pt + acc,
                      radius: 1.5pt,
                      fill: white,
                      inset: (x: 4pt, y: 1.8pt),
                    )[#text(font: f-sans, size: 7.2pt, top-edge: "bounds", bottom-edge: "bounds", fill: acc, weight: "bold")[#kind]],
                  ),
                )
                #h(4pt)
                #text(font: f-serif, size: 9.0pt, style: "italic", fill: rgb("#46403A"))[#txt]
              ],
              toc-dots(),
              text(font: f-serif, size: 9.0pt, fill: c-muted)[#pg-at(slbl)],
            )
          ]
        ]
      ]
    ]
  ]
}

// ============================================================================
// 3. Chapter Opener
// ============================================================================
#let chapter-opener(
  num: "Chapter 1",
  title: "",
  sections: (),
  intro: [],
  img-path: none,
  epigraph: none,
  lbl: none,
) = {
  current-chapter.update(num + ": " + title)
  show-footer.update(true)
  pagebreak(weak: true)
  if lbl != none [#metadata(num) #lbl]
  context {
    let acc = book-accent.get()
    let tint = accent-tint(acc)
    let bdr = accent-border(acc)

    block(
      width: 100%,
      breakable: false,
      above: 0pt,
      below: 14pt,
    )[
      #line(length: 100%, stroke: 2.2pt + acc)
      #v(-1.8pt)
      #line(length: 100%, stroke: 0.5pt + bdr)
      #v(10pt)
      #grid(
        columns: (1fr, 39mm),
        column-gutter: 12pt,
        align: horizon,
        [
          #box(
            fill: acc,
            radius: 2.5pt,
            inset: (x: 9pt, y: 3.8pt),
          )[
            #text(font: f-sans, size: 10.2pt, fill: white, weight: "bold", tracking: 0.8pt)[#num]
          ]
          #block(width: 100%, above: 8pt, below: 8.5pt)[
            #set text(hyphenate: false)
            #set par(leading: 0.72em, justify: false)
            #text(font: f-display, size: 17.5pt, fill: rgb("#181614"), weight: "bold")[#title]
          ]
          #box(
            width: 100%,
            fill: tint,
            stroke: (left: 2pt + acc),
            inset: (x: 9.5pt, y: 6pt),
            radius: (right: 2.5pt),
          )[
            #set text(hyphenate: false)
            #set par(leading: 0.72em, justify: false)
            #text(font: f-sans, size: 8.6pt, fill: acc, weight: "bold")[In This Chapter]#h(6pt)#text(font: f-serif, size: 9.1pt, fill: rgb("#2C2926"))[
              #for (idx, s) in sections.enumerate() [
                #if idx > 0 [#h(3pt)#text(fill: acc, weight: "bold")[·]#h(3pt)]#text(fill: acc, weight: "bold")[§#(idx + 1)] #s
              ]
            ]
          ]
          #v(8pt)
          #block(width: 100%, below: 0pt)[
            #set text(font: f-serif, size: 10.0pt, fill: c-text, hyphenate: false)
            #set par(leading: 0.76em, justify: false)
            #text(font: f-sans, size: 9.0pt, fill: acc, weight: "bold")[Overview:]#h(4pt)#intro
            #if epigraph != none [
              #v(2pt)
              #align(right)[
                #text(font: f-serif, size: 9.0pt, style: "italic", fill: c-muted)[#epigraph]
              ]
            ]
          ]
        ],
        align(center + horizon)[
          #if img-path != none {
            let raw = measure(image(img-path))
            let aspect = raw.width / raw.height
            let w = calc.min(39mm.to-absolute(), 48mm.to-absolute() * aspect)
            image(img-path, width: w)
          }
        ],
      )
      #v(9pt)
      #line(length: 100%, stroke: 0.75pt + bdr)
    ]
  }
}

// ============================================================================
// 4. Section Title, Warm-Up + Key Focus Panel, and Light Section Lead
// ============================================================================
#let sec-title(sec-num, title, lbl: none) = context {
  let acc = book-accent.get()
  block(breakable: false, sticky: true, above: 20pt, below: 10pt)[
    #if lbl != none [#metadata(sec-num) #lbl]
    #grid(
      columns: (auto, 1fr),
      column-gutter: 10pt,
      align: horizon,
      box(
        fill: acc,
        radius: (top-left: 2pt, bottom-left: 2pt, top-right: 8pt, bottom-right: 2pt),
        inset: (x: 9.5pt, y: 4.8pt),
      )[
        #text(font: f-sans, size: 10.6pt, fill: white, weight: "bold", tracking: 0.5pt)[#sec-num]
      ],
      block[
        #set text(hyphenate: false)
        #set par(leading: 0.72em, justify: false)
        #text(font: f-display, size: 15.6pt, fill: rgb("#161616"), weight: "bold")[#title]
      ],
    )
    #v(3.2mm)
    #line(length: 100%, stroke: 0.8pt + accent-border(acc))
  ]
}

#let section-intro-panel(
  scenario: [],
  questions: (),
  focus: (),
) = context {
  let acc = book-accent.get()
  let tint = accent-tint(acc)
  let bdr = accent-border(acc)

  block(width: 100%, breakable: false, sticky: true, above: 5pt, below: 12pt)[
    #grid(
      columns: (1fr, 52mm),
      column-gutter: 5.5mm,
      align: top,
      // Left: Warm-Up Problem
      box(
        width: 100%,
        fill: tint,
        stroke: 0.7pt + bdr,
        radius: 3.5pt,
        inset: (x: 10.5pt, top: 2pt, bottom: 9pt),
      )[
        #box(
          fill: acc,
          radius: (bottom: 3pt),
          inset: (x: 8pt, y: 3pt),
        )[
          #text(font: f-sans, size: 9.0pt, fill: white, weight: "bold", tracking: 0.5pt)[Warm-Up Problem]
        ]
        #v(5pt)
        #block(width: 100%, below: 0pt)[
          #set text(font: f-serif, size: 10.1pt, fill: rgb("#26221E"), hyphenate: false)
          #set par(leading: 0.76em, spacing: 0.92em, justify: false)
          #scenario
        ]
        #if questions.len() > 0 [
          #v(5pt)
          #line(length: 100%, stroke: (paint: bdr, thickness: 0.55pt, dash: "dashed"))
          #v(4pt)
          #block(below: 3.5pt)[#text(font: f-sans, size: 9.0pt, fill: acc, weight: "bold")[Discussion]]
          #set text(font: f-serif, size: 9.8pt, fill: c-text, hyphenate: false)
          #set par(leading: 0.74em, justify: false)
          #for (idx, q) in questions.enumerate() [
            #block(width: 100%, above: if idx == 0 { 0pt } else { 5pt }, below: 0pt)[
              #grid(
                columns: (auto, 1fr),
                column-gutter: 4pt,
                align: top,
                [#(idx + 1).],
                [#q],
              )
            ]
          ]
        ]
      ],

      // Right: Key Focus
      box(
        width: 100%,
        fill: white,
        stroke: (top: 2.4pt + acc, left: 0.6pt + bdr, right: 0.6pt + bdr, bottom: 0.6pt + bdr),
        radius: (bottom: 3.5pt),
        inset: (x: 9.5pt, y: 8pt),
      )[
        #align(center)[
          #text(font: f-sans, size: 9.6pt, fill: acc, weight: "bold", tracking: 0.8pt)[Key Focus]
        ]
        #v(3.5pt)
        #line(length: 100%, stroke: 0.5pt + bdr)
        #v(5pt)
        #set text(font: f-serif, size: 9.6pt, fill: rgb("#2C2824"), hyphenate: false)
        #set par(justify: false, leading: 0.74em)
        #for (idx, f) in focus.enumerate() [
          #block(width: 100%, above: if idx == 0 { 0pt } else { 5.5pt }, below: 0pt)[
            #grid(
              columns: (auto, 1fr),
              column-gutter: 4pt,
              align: top,
              text(fill: acc, weight: "bold")[▸],
              [#f],
            )
          ]
        ]
      ]
    )
  ]
}

#let section-lead(hook, focus: ()) = context {
  let acc = book-accent.get()
  block(width: 100%, breakable: false, sticky: true, above: 4pt, below: 10.5pt)[
    #box(
      width: 100%,
      stroke: (left: 2.2pt + acc),
      inset: (left: 10pt, right: 2pt, top: 2.5pt, bottom: 2.5pt),
    )[
      #set text(font: f-serif, size: 10.1pt, fill: rgb("#2B2620"), hyphenate: false)
      #set par(leading: 0.76em, justify: false, spacing: 0.92em)
      #hook
      #if focus.len() > 0 [
        #v(4pt)
        #text(font: f-sans, size: 8.6pt, fill: acc, weight: "bold")[Focus: ]
        #text(font: f-serif, size: 9.0pt, style: "italic", fill: c-muted)[#focus.join("  ·  ")]
      ]
    ]
  ]
}

// ============================================================================
// 5. Figures, Side Notes, and Half-Split Layouts
// ============================================================================
#let smart-image(img-path, max-w: 98%, max-h: 82mm, framed: false, bdr: none) = context layout(ly => {
  let raw = measure(image(img-path))
  let aspect = raw.width / raw.height
  let avail-w = if type(max-w) == ratio { ly.width * max-w } else { max-w.to-absolute() }
  let w = calc.min(avail-w, max-h.to-absolute() * aspect)
  let pic = image(img-path, width: w)
  align(center, if framed {
    box(radius: 3.5pt, clip: true, stroke: 0.65pt + bdr, pic)
  } else {
    pic
  })
})

#let blend-figure(img-path, fig-id: none, caption: "", max-h: 104mm, max-w: 100%, placement: none) = {
  let inner = block(
    width: 100%,
    breakable: false,
    above: if placement == none { 8.5pt } else { 0pt },
    below: if placement == none { 9.5pt } else { 0pt },
  )[
    #if img-path != none {
      smart-image(img-path, max-w: max-w, max-h: max-h)
    }
    #if caption != "" or fig-id != none [
      #v(4.5pt)
      #set text(font: f-serif, size: 9.0pt, style: "italic", fill: c-muted, hyphenate: false)
      #set par(leading: 0.68em, justify: false)
      #align(center)[#if fig-id != none [#text(font: f-sans, size: 8.8pt, style: "normal", weight: "bold", fill: c-text)[Figure #fig-id] #h(4pt) #caption] else [#caption]]
    ]
  ]
  if placement != none {
    figure(placement: placement, gap: 5pt, inner)
  } else {
    inner
  }
}

#let side-figure = blend-figure

#let photo-figure(img-path, fig-id: none, caption: "", max-h: 66mm, width: 88%, placement: none) = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  let inner = block(
    width: 100%,
    breakable: false,
    above: if placement == none { 9pt } else { 0pt },
    below: if placement == none { 10pt } else { 0pt },
  )[
    #if img-path != none {
      smart-image(img-path, max-w: width, max-h: max-h, framed: true, bdr: bdr)
    }
    #if caption != "" or fig-id != none [
      #v(4.5pt)
      #set text(font: f-serif, size: 9.0pt, style: "italic", fill: c-muted, hyphenate: false)
      #set par(leading: 0.68em, justify: false)
      #align(center)[#if fig-id != none [#text(font: f-sans, size: 8.8pt, style: "normal", weight: "bold", fill: c-text)[Figure #fig-id] #h(4pt) #caption] else [#caption]]
    ]
  ]
  if placement != none {
    figure(placement: placement, gap: 5pt, inner)
  } else {
    inner
  }
}

#let side-note(kind: "Note", body) = context {
  let acc = book-accent.get()
  block(
    width: 100%,
    breakable: true,
    fill: none,
    stroke: (left: 1.8pt + acc),
    inset: (left: 9.5pt, right: 2pt, y: 2.5pt),
    above: 8pt,
    below: 8pt,
  )[
    #block(breakable: false, sticky: true, below: 3.5pt)[
      #if kind == "Think" [
        #box(
          height: 0.72em,
          baseline: 0em,
          align(horizon, circle(radius: 5pt, fill: acc, align(center + horizon, text(font: f-sans, size: 7pt, fill: white, weight: "bold")[?]))),
        )
        #h(3.5pt)
      ]
      #text(font: f-sans, size: 9.2pt, fill: acc, weight: "bold")[#kind]
    ]
    #set text(font: f-serif, size: 10.0pt, fill: rgb("#2F2B26"), hyphenate: false)
    #set par(leading: 0.76em, justify: false, spacing: 0.96em)
    #body
  ]
}

// Companion figure-aside wrapper (for mascot / sidebar figures next to prose)
#let figure-aside(
  side: "right",
  fig-width: 58mm,
  img-path: none,
  fig-id: none,
  caption: "",
  max-h: 66mm,
  extra-card: none,
  body,
) = {
  let eff-w = calc.max(fig-width, 44mm)
  let fig-col = [
    #if img-path != none [
      #blend-figure(img-path, fig-id: fig-id, caption: caption, max-h: max-h, max-w: 100%)
    ]
    #if extra-card != none [
      #v(3pt)
      #extra-card
    ]
  ]
  let text-col = [
    #set text(hyphenate: false)
    #set par(justify: false, leading: 0.78em, spacing: 0.96em)
    #body
  ]
  block(width: 100%, above: 9pt, below: 10pt)[
    #if side == "left" {
      grid(columns: (eff-w, 1fr), column-gutter: 6mm, align: top, fig-col, text-col)
    } else {
      grid(columns: (1fr, eff-w), column-gutter: 6mm, align: top, text-col, fig-col)
    }
  ]
}

// Half-split layout: defaults to fig-width: 70mm (within 68-72mm) for comfortable English prose width
#let half-split(
  side: "right",
  fig-width: 70mm,
  img-path: none,
  fig-id: none,
  caption: "",
  max-h: 94mm,
  framed: false,
  valign: horizon,
  extra-card: none,
  body,
) = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  let eff-w = calc.min(calc.max(fig-width, 40mm), 72mm)
  let fig-col = [
    #if img-path != none [
      #block(width: 100%, breakable: false)[
        #smart-image(img-path, max-w: 100%, max-h: max-h, framed: framed, bdr: bdr)
        #if caption != "" or fig-id != none [
          #v(4pt)
          #set text(font: f-serif, size: 8.8pt, style: "italic", fill: c-muted, hyphenate: false)
          #set par(leading: 0.68em, justify: false)
          #align(center)[#if fig-id != none [#text(font: f-sans, size: 8.6pt, style: "normal", weight: "bold", fill: c-text)[Figure #fig-id] #h(4pt) #caption] else [#caption]]
        ]
      ]
    ]
    #if extra-card != none [
      #v(4pt)
      #extra-card
    ]
  ]
  let text-col = [
    #set text(hyphenate: false)
    #set par(justify: false, leading: 0.78em, spacing: 0.96em)
    #body
  ]
  block(width: 100%, breakable: false, above: 9.5pt, below: 10.5pt)[
    #if side == "left" {
      grid(columns: (eff-w, 1fr), column-gutter: 6mm, align: valign, fig-col, text-col)
    } else {
      grid(columns: (1fr, eff-w), column-gutter: 6mm, align: valign, text-col, fig-col)
    }
  ]
}

#let spread-block(side: "left", sidebar: [], main: []) = {
  let sb = [
    #set text(hyphenate: false)
    #set par(justify: false)
    #sidebar
  ]
  if side == "left" {
    grid(columns: (50mm, 1fr), column-gutter: 6mm, align: top, sb, main)
  } else {
    grid(columns: (1fr, 50mm), column-gutter: 6mm, align: top, main, sb)
  }
}

#let info-card(glyph: "Note", title: "Background Note", body) = context {
  let acc = book-accent.get()
  block(
    width: 100%,
    breakable: true,
    fill: none,
    stroke: (left: 2.0pt + acc),
    inset: (left: 10.5pt, right: 2pt, top: 3pt, bottom: 3pt),
    above: 9.5pt,
    below: 9.5pt,
  )[
    #block(breakable: false, sticky: true, below: 3.5pt)[
      #col-badge(glyph, color: acc) #h(4pt) #text(font: f-sans, size: 9.5pt, fill: acc, weight: "bold", hyphenate: false)[#title]
    ]
    #set text(font: f-serif, size: 10.1pt, fill: rgb("#2B2620"), hyphenate: false)
    #set par(leading: 0.76em, justify: false, spacing: 0.96em)
    #body
  ]
}

// ============================================================================
// 6. Notched Outline / Theorem Box, Worked Example, Dialogue, Think & Discuss, Science Walk
// ============================================================================
#let outline-box(
  glyph: "R",
  title: "Core Principle",
  stroke-color: none,
  tip: none,
  tip-title: "Mathematical Corollary · Engineering Takeaway",
  body,
) = context {
  let sc = if stroke-color != none { stroke-color } else { book-accent.get() }
  block(
    width: 100%,
    breakable: false,
    above: 17pt,
    below: 10.5pt,
  )[
    #box(
      width: 100%,
      radius: 5pt,
      fill: none,
      stroke: 0.9pt + sc,
      inset: (top: 13.5pt, bottom: 10pt, left: 13pt, right: 12pt),
    )[
      #place(top + left, dx: 0pt, dy: -21pt)[
        #box(fill: c-paper, inset: (x: 6pt, y: 1.5pt))[
          #col-badge(glyph, color: sc) #h(4pt) #text(font: f-sans, size: 10.0pt, fill: sc, weight: "bold", hyphenate: false)[#title]
        ]
      ]
      #set par(leading: 0.78em, justify: true, spacing: 0.96em)
      #set list(tight: false, spacing: 0.78em, body-indent: 0.45em)
      #set enum(tight: false, spacing: 0.78em, body-indent: 0.45em)
      #body
      #if tip != none [
        #v(6.5pt)
        #line(length: 100%, stroke: (paint: accent-border(sc), thickness: 0.55pt, dash: "dashed"))
        #block(above: 6.5pt, below: 0pt)[
          #set text(font: f-serif, size: 9.8pt, fill: rgb("#2B2620"))
          #set par(leading: 0.76em, justify: true, spacing: 0.92em)
          #col-badge("Tip", color: sc) #h(3.5pt) #text(font: f-sans, size: 9.3pt, fill: sc, weight: "bold")[#tip-title: ]#tip
        ]
      ]
    ]
  ]
}

#let theorem-box(name, statement, proof: none, tip: none, tip-title: "Mathematical Corollary · Engineering Takeaway") = {
  outline-box(glyph: "T", title: name, stroke-color: c-sci-blue, tip: tip, tip-title: tip-title)[
    #block(below: if proof != none { 7pt } else { 0pt })[#statement]
    #if proof != none [
      #line(length: 100%, stroke: (paint: c-sci-light, thickness: 0.55pt, dash: "dashed"))
      #block(above: 7.5pt)[
        #set text(font: f-serif, size: 10.0pt)
        #set par(leading: 0.76em, justify: true, spacing: 0.92em)
        #text(font: f-sans, size: 9.4pt, fill: c-sci-blue, weight: "bold")[Proof.]#h(5pt)#proof
      ]
    ]
  ]
}

#let example-box(num, title, problem, solution) = context {
  let acc = book-accent.get()
  block(
    width: 100%,
    breakable: true,
    stroke: (left: 2.2pt + accent-border(acc)),
    inset: (left: 12.5pt, y: 5pt),
    above: 10.5pt,
    below: 10.5pt,
  )[
    #set par(leading: 0.76em, justify: true, spacing: 0.96em)
    #block(breakable: false, sticky: true, below: 7.5pt)[
      #block(breakable: false, sticky: true, below: 4.5pt)[
        #box(height: 0.85em, baseline: 0.08em, align(horizon, box(fill: acc, radius: 2pt, inset: (x: 5.5pt, y: 1.5pt))[#text(font: f-sans, size: 8.8pt, fill: white, weight: "bold")[Example #num]]))
        #h(5pt)
        #text(font: f-sans, size: 10.2pt, fill: acc, weight: "bold", hyphenate: false)[#title]
      ]
      #problem
    ]
    #block(above: 8pt)[
      #set text(font: f-serif, size: 10.1pt, fill: rgb("#332E29"))
      #set par(leading: 0.76em, justify: true, spacing: 0.92em)
      #text(font: f-sans, size: 9.4pt, fill: acc, weight: "bold")[Solution.]#h(5pt)#solution
    ]
  ]
}

#let dialogue-strip(title: none, ..turns) = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  let pos-turns = turns.pos()
  block(width: 100%, breakable: true, above: 12pt, below: 12pt)[
    #if title != none [
      #block(breakable: false, sticky: true, below: 8pt)[
        #col-badge("W", color: acc) #h(4pt) #text(font: f-sans, size: 10.0pt, fill: acc, weight: "bold")[#title]
      ]
    ]
    #for (idx, turn) in pos-turns.enumerate() [
      #let (avatar, speaker, words) = turn
      #block(width: 100%, breakable: false, above: if idx == 0 { 0pt } else { 8pt }, below: 0pt)[
        #grid(
          columns: (20mm, 1fr),
          column-gutter: 8pt,
          align: horizon,
          if avatar != none { image(avatar, width: 19mm, height: 19mm, fit: "contain") } else { [] },
          box(
            width: 100%,
            radius: 5pt,
            fill: rgb("#FFFEFA"),
            stroke: 0.65pt + bdr,
            inset: (x: 11pt, y: 8pt),
          )[
            #set text(size: 9.8pt)
            #set par(leading: 0.68em, justify: false, spacing: 0.72em)
            #text(font: f-sans, size: 9.4pt, fill: acc, weight: "bold")[#speaker: ]#words
          ]
        )
      ]
    ]
  ]
}

#let discussion-box(title: "Think & Discuss", body) = context {
  let acc = book-accent.get()
  block(
    width: 100%,
    breakable: true,
    fill: none,
    stroke: (left: 2.2pt + acc),
    inset: (left: 11pt, right: 4pt, top: 3pt, bottom: 3pt),
    above: 10.5pt,
    below: 10.5pt,
  )[
    #block(breakable: false, sticky: true, below: 4.5pt)[
      #box(
        height: 0.85em,
        baseline: 0.08em,
        align(
          horizon,
          box(fill: acc, radius: 2pt, inset: (x: 6pt, y: 1.8pt))[
            #text(font: f-sans, size: 8.8pt, fill: white, weight: "bold")[Think & Discuss]
          ],
        ),
      )
      #if title != "Think & Discuss" [
        #h(5pt)
        #text(font: f-sans, size: 9.8pt, fill: acc, weight: "bold")[#title]
      ]
    ]
    #set text(size: 9.8pt)
    #set par(leading: 0.70em, justify: false, spacing: 0.75em)
    #body
  ]
}

#let science-walk(kind: "Science Walk", title: "", img-path: none, img-caption: none, max-h: 64mm, body) = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  let is-wide = if img-path != none {
    let raw = measure(image(img-path))
    (raw.width / raw.height) >= 1.32
  } else {
    false
  }
  block(
    width: 100%,
    breakable: if img-path == none or is-wide { true } else { false },
    stroke: (top: 1.35pt + acc, bottom: 0.55pt + bdr),
    fill: none,
    inset: (x: 2pt, y: 9pt),
    above: 11pt,
    below: 11pt,
  )[
    #block(breakable: false, sticky: true, below: 7pt)[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 8pt,
        align: horizon,
        box(fill: acc, radius: 2pt, inset: (x: 7pt, y: 2.5pt))[
          #text(font: f-sans, size: 9.2pt, fill: white, weight: "bold", tracking: 0.6pt)[#kind]
        ],
        text(font: f-display, size: 11.8pt, fill: rgb("#1E1C1A"), weight: "bold")[#title],
      )
    ]
    #set text(font: f-serif, size: 10.2pt, fill: rgb("#292623"))
    #set par(leading: 0.78em, justify: true, spacing: 0.96em)
    #set list(tight: false, spacing: 0.65em, body-indent: 0.45em)
    #set enum(tight: false, spacing: 0.65em, body-indent: 0.45em)
    #if img-path != none {
      if is-wide {
        block(width: 100%, breakable: false, below: 7pt)[
          #smart-image(img-path, max-w: 98%, max-h: max-h, framed: true, bdr: bdr)
          #if img-caption != none [
            #v(3pt)
            #align(center, text(font: f-serif, size: 8.8pt, style: "italic", fill: c-muted)[#img-caption])
          ]
        ]
        body
      } else {
        grid(
          columns: (1fr, 48mm),
          column-gutter: 6mm,
          align: top,
          body,
          blend-figure(img-path, caption: if img-caption != none { img-caption } else { "" }, max-h: 48mm, max-w: 100%),
        )
      }
    } else {
      body
    }
  ]
}

// ============================================================================
// 7. Sub-Headings, Three-Line Tables, Hands-On Labs & Practice Exercises
// ============================================================================
#let sub-heading(title) = context {
  let acc = book-accent.get()
  block(breakable: false, sticky: true, above: 16pt, below: 7.5pt)[
    #set text(hyphenate: false)
    #set par(leading: 0.72em, justify: false)
    #text(font: f-sans, size: 11.6pt, fill: acc, weight: "bold")[#title]
  ]
}

#let renjiao-table(columns: (), headers: (), inset-y: 6pt, ..cells) = context {
  let acc = book-accent.get()
  block(width: 100%, breakable: true, above: 9.5pt, below: 9.5pt)[
    #set text(size: 9.6pt, hyphenate: false)
    #set par(justify: false, leading: 0.72em, spacing: 0.85em)
    #show table.cell: set block(breakable: false)
    #table(
      columns: columns,
      align: (x, y) => {
        let col-w = columns.at(x, default: auto)
        if y == 0 or x == 0 {
          center + horizon
        } else if type(col-w) == ratio and col-w <= 15% {
          center + horizon
        } else {
          left + horizon
        }
      },
      inset: (x: 6.5pt, y: inset-y),
      stroke: (x, y) => (
        top: if y == 0 { 1.2pt + acc } else if y == 1 { 0.75pt + acc } else { 0.4pt + rgb("#E2D9C8") },
        bottom: none,
        left: none,
        right: none,
      ),
      fill: (x, y) => if y == 0 { accent-tint(acc) } else if calc.rem(y, 2) == 0 { c-tbl-alt } else { white },
      table.header(..headers.map(h => text(font: f-sans, size: 9.2pt, fill: acc, weight: "bold")[#h])),
      ..cells.pos(),
      table.hline(stroke: 1.2pt + acc),
    )
  ]
}

#let lab-header(kind: "Hands-On Lab", num: "", title: "", lbl: none) = context {
  let acc = book-accent.get()
  block(breakable: false, sticky: true, above: 16pt, below: 8.5pt)[
    #if lbl != none [#metadata(title) #lbl]
    #grid(
      columns: (auto, auto, 1fr),
      column-gutter: 8pt,
      align: horizon,
      box(fill: acc, radius: 2.5pt, inset: (x: 8.5pt, y: 4pt))[
        #text(font: f-sans, size: 9.6pt, fill: white, weight: "bold", tracking: 0.5pt)[
          #kind #if num != "" [#num]
        ]
      ],
      block[
        #set text(hyphenate: false)
        #set par(leading: 0.72em, justify: false)
        #text(font: f-display, size: 13.0pt, fill: rgb("#181818"), weight: "bold")[#title]
      ],
      line(length: 100%, stroke: (paint: accent-border(acc), thickness: 0.9pt, dash: "dotted")),
    )
  ]
}

#let lab-sub(label) = context {
  let acc = book-accent.get()
  block(breakable: false, sticky: true, above: 11.5pt, below: 5.5pt)[
    #text(font: f-sans, size: 9.8pt, fill: acc, weight: "bold")[#label]
  ]
}

#let rounded-section-panel(glyph: "S", title: "", lbl: none, new-page: false, body) = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  if new-page { pagebreak(weak: true) } else { v(6pt) }
  block(width: 100%, breakable: true, above: 10pt, below: 8.5pt)[
    #block(breakable: false, sticky: true, below: 8.5pt)[
      #if lbl != none [#metadata(title) #lbl]
      #grid(
        columns: (auto, 1fr),
        column-gutter: 8pt,
        align: horizon,
        box(
          fill: acc,
          radius: 2.5pt,
          inset: (x: 10pt, y: 4.5pt),
        )[
          #text(font: f-sans, size: 10.4pt, fill: white, weight: "bold", tracking: 0.6pt, hyphenate: false)[#title]
        ],
        line(length: 100%, stroke: 1pt + bdr),
      )
    ]
    #body
  ]
}

#let practice-sub(label) = context {
  let acc = book-accent.get()
  block(breakable: false, sticky: true, above: 11.5pt, below: 6pt)[
    #text(font: f-sans, size: 10.0pt, fill: acc, weight: "bold")[#label]
  ]
}

// True / False item: (num) statement ........ ( T / F )
#let tf-q(num, statement) = block(width: 100%, breakable: false, above: 6.0pt, below: 6.0pt)[
  #set text(size: 10.2pt, hyphenate: false)
  #set par(leading: 0.76em, justify: false)
  #pad(left: 0.6em)[
    #grid(
      columns: (auto, 1fr, auto),
      column-gutter: (4pt, 8pt),
      align: (top, top, bottom),
      [(#num)],
      [#statement],
      text(font: f-sans, size: 9.0pt, fill: c-muted)[(  T  /  F  )],
    )
  ]
]

// 4-option multiple choice item
#let mc-q(num, stem, a, b, c, d) = {
  let opt-cell(lbl, content) = grid(
    columns: (auto, 1fr),
    column-gutter: 4pt,
    align: top,
    [#lbl.],
    [#content],
  )
  block(width: 100%, breakable: false, above: 10.5pt, below: 10.5pt)[
    #set text(hyphenate: false)
    #set par(leading: 0.76em, justify: false)
    #block(width: 100%, below: 6.5pt)[
      #set text(size: 10.2pt)
      #grid(
        columns: (auto, 1fr, auto),
        column-gutter: (5pt, 8pt),
        align: (top, top, bottom),
        [#num.],
        [#stem],
        text(font: f-sans, size: 9.0pt, fill: c-muted)[(#h(1.8em))],
      )
    ]
    #pad(left: 1.2em)[
      #set text(size: 9.8pt, hyphenate: false)
      #set par(leading: 0.72em, justify: false)
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 12pt,
        row-gutter: 8pt,
        opt-cell("A", a), opt-cell("B", b),
        opt-cell("C", c), opt-cell("D", d),
      )
    ]
  ]
}

#let method-review-box(title: "", body) = {
  outline-box(glyph: "M", title: "Scientific Method: " + title)[
    #set text(font: f-serif, size: 10.1pt)
    #set par(leading: 0.76em, justify: true)
    #body
  ]
}

#let flow-diagram(steps: (), caption: "Mechanism Flow") = context {
  let acc = book-accent.get()
  let bdr = accent-border(acc)
  block(width: 100%, breakable: false, spacing: 9pt)[
    #for (idx, st) in steps.enumerate() [
      #rect(
        width: 100%,
        radius: 3.5pt,
        stroke: 0.75pt + bdr,
        fill: white,
        inset: (y: 6.5pt, x: 7pt),
      )[
        #align(center, text(font: f-serif, size: 9.0pt, fill: c-text)[#st])
      ]
      #if idx < steps.len() - 1 [
        #v(-4pt)
        #align(center, text(size: 8.8pt, fill: acc)[↓])
        #v(-4pt)
      ]
    ]
    #v(2pt)
    #align(center, text(font: f-serif, size: 8.6pt, style: "italic", fill: c-muted)[#caption])
  ]
}
