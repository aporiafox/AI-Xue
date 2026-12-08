#import "../template/textbook-theme-en.typ": *

// ============================================================================
// Foundations of AI Volume 2 (English Edition) — Front Matter
// Cover, Inner Title Page, Colophon (with Question #0), To the Reader, 2-Page TOC, Preface
// ============================================================================

#book-cover(
  series: "HIGH-SCHOOL AI LITERACY TEXTBOOK",
  edition-tag: "Self-Contained Mathematical Edition",
  title: [Foundations\ of AI],
  seal: none,
  subtitle: "First-Principles Math · Bounds · Ethics",
  tagline: "Token geometry, quadratic attention, alignment bounds, and agent sandboxes—derived strictly with high-school math.",
  level: "FOUNDATIONS SERIES",
  volume: "VOLUME 2",
  banner-color: rgb("#3B789E"),
  sub-band-color: rgb("#23506D"),
  editors: "Lead Author & Editor: Jiankun Gao · Foundations of AI Editorial Team",
  cover-img: "../assets/characters_v3_sketch/cover_vol2_sketch.jpg",
)

#inner-title-page(
  series: "HIGH-SCHOOL AI LITERACY TEXTBOOK",
  title: "Foundations of AI",
  seal: none,
  level: "SELF-CONTAINED MATHEMATICAL EDITION",
  volume: "VOLUME 2",
  editors: "Lead Author & Editor: Jiankun Gao · Foundations of AI Editorial Team",
)

#copyright-page(
  volume: "Volume 2",
  focus-note: "Underlying LLM computation mechanisms, 11 numbered micro-theorems, 9 engineering criteria, and human-AI governance bounds (Self-Contained Mathematical Edition).",
)

// ----------------------------------------------------------------------------
// To the Reader: From Intuition to Quantitative Rigor
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #v(2mm)
  #block(breakable: false, sticky: true, below: 10pt)[
    #text(font: f-display, size: 20pt, fill: c-sci-blue, weight: "bold")[To the Reader]
    #h(8pt)
    #text(font: f-serif, size: 11pt, style: "italic", fill: c-muted)[— From Surface Intuition to Quantitative Rigor]
    #v(3mm)
    #line(length: 100%, stroke: 1.2pt + c-sci-blue)
    #v(-2pt)
    #line(length: 100%, stroke: 0.45pt + c-sci-light)
  ]

  #spread-block(
    side: "left",
    sidebar: [
      #v(1mm)
      #side-figure("../assets/characters_v3_sketch/avatar_DS_sticker.png", caption: "DeepSeek · Exploring the Math Foundations", max-h: 44mm)
      #v(3mm)
      #side-note(kind: "Cross-Disciplinary")[
        This volume relies strictly on high-school mathematics: vector dot products, logarithms and exponentials, set intersections, and binomial probability. No multivariable calculus is required.
      ]
    ],
    main: [
      #p[Welcome to #strong[Foundations of AI · Volume 2]. While the companion Volume 1 surveys the history and rhetoric of modern AI models, this English edition of #strong[Volume 2 is completely self-contained]—you do not need to have read Volume 1 to follow every example, derivation, and engineering rule here.]
      #p[Rather than trading in vague metaphors or jumping straight into research-level tensor calculus, this book steps straight inside modern neural networks and agent systems to pin down their exact mathematical bounds. The eight chapters form two parts: #strong[Part I (Chapters 1–4)] covers representation geometry, the attention compute and memory ledger, probabilistic sampling, and hardware rooflines; #strong[Part II (Chapters 5–8)] tackles preference alignment, multi-model voting, multimodal pooling and diffusion, and agent security economics.]
      #p[Across these chapters, you will derive #strong[20 quantitative bounds—11 numbered micro-theorems and 9 engineering criteria]—each kept within two to four lines of elementary algebra, paired with concrete takeaways, hands-on labs, and worked exercises. Our goal is simple: to turn AI from a black box of hype into a transparent tool whose costs, failure modes, and boundaries you can estimate on scratch paper.]
    ]
  )
  #v(4mm)
  #info-card(glyph: "M", title: "How to Study This Volume")[
    Whenever you see an astonishing AI demo—or a baffling mistake—reach for vectors, probabilities, and inequalities before guessing. For each theorem, follow three core steps—(1) read the concrete phenomenon it answers, (2) cover the proof and derive the 2–4 line argument yourself, and (3) plug in extreme edge cases to see where the assumptions break—then turn the bound into a daily engineering habit.
  ]
  #p[All curriculum architecture, derivations, worked solutions, and final text are authored and verified by Jiankun Gao; see the Colophon for full disclosure on non-authorial AI-assisted consistency checks.]
  #v(6mm)
  #align(right)[
    #set text(font: f-serif, size: 10pt, style: "italic", fill: c-muted)
    #set par(leading: 0.72em, justify: false)
    Jiankun Gao · Foundations of AI Editorial Team \
    December 2026
  ]
]

// ----------------------------------------------------------------------------
// 2-Page Dynamic TOC
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "CONTENTS", subtitle: "Volume 2 · Self-Contained Mathematical Edition")

  #toc-front-row("Preface: When Intuition Runs Out", <preface-start>)
  #v(2pt)

  #toc-chapter("Ch. 1", "How Text Becomes Numbers: Tokenization and Embeddings", <ch1-start>, items: (
    ("sec", "1.1  BPE Tokenization and Character Blind Spots", <ch1-s1>),
    ("sec", "1.2  Embedding Space and the Chord-Length Identity", <ch1-s2>),
    ("Lab", "Hand-Tracing BPE Merges & Letter-Splitting Tests", <ch1-lab>),
    ("sec", "Chapter Summary / Exercises", <ch1-review>),
  ))
  #v(4pt)

  #toc-chapter("Ch. 2", "The Attention Ledger: Causal Masks and the Quadratic Wall", <ch2-start>, items: (
    ("sec", "2.1  Causal Attention and Convex-Combination Bounds", <ch2-s1>),
    ("sec", "2.2  The Quadratic Wall, KV Cache, and MLA Compression", <ch2-s2>),
    ("Lab", "Concurrency Slot Budgeting & Needle-in-a-Haystack Test", <ch2-lab>),
    ("sec", "Chapter Summary / Exercises", <ch2-review>),
  ))
  #v(4pt)

  #toc-chapter("Ch. 3", "Rolling a Weighted Die: Softmax and Temperature", <ch3-start>, items: (
    ("sec", "3.1  Softmax Distributions and Temperature Scaling", <ch3-s1>),
    ("sec", "3.2  Nucleus (Top-p) Truncation and Breaking Greedy Loops", <ch3-s2>),
    ("Lab", "Card-Draw Temperature Die & Diversity Probe", <ch3-lab>),
    ("sec", "Chapter Summary / Exercises", <ch3-review>),
  ))
  #v(4pt)

  #toc-chapter("Ch. 4", "Is Bigger Always Better? Scaling Laws, Roofline Limits, and MoE", <ch4-start>, items: (
    ("sec", "4.1  Power-Law Scaling and Streaming Latency Bottlenecks", <ch4-s1>),
    ("sec", "4.2  MoE Memory-Compute Decoupling & Edge-Cloud Sizing", <ch4-s2>),
    ("Lab", "GPU VRAM Budgeting & Streaming Speed Audit", <ch4-lab>),
    ("sec", "Chapter Summary / Exercises", <ch4-review>),
  ))
]

#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "CONTENTS (Continued)")

  #toc-chapter("Ch. 5", "The Math of People-Pleasing: Preference Alignment and the Alignment Tax", <ch5-start>, items: (
    ("sec", "5.1  From Next-Token Prediction to Assistant: SFT, RLHF & DPO", <ch5-s1>),
    ("sec", "5.2  When Flattery Beats Truth: Sycophancy and Alignment Tax", <ch5-s2>),
    ("Lab", "Do Leading Prompts Make a Model Flip Its Answer?", <ch5-lab>),
    ("sec", "Chapter Summary / Exercises", <ch5-review>),
  ))
  #v(3pt)

  #toc-chapter("Ch. 6", "Ask More Times, Ask More Models: Sampling, Verification, and Majority Voting", <ch6-start>, items: (
    ("sec", "6.1  Think Longer or Try More: Test-Time Compute & Pass@k", <ch6-s1>),
    ("sec", "6.2  Asking Multiple Models: Parallel Verifiers vs. Majority Vote", <ch6-s2>),
    ("Lab", "Simulating Three-Vote Majority Traps with Playing Cards", <ch6-lab>),
    ("sec", "Chapter Summary / Exercises", <ch6-review>),
  ))
  #v(3pt)

  #toc-chapter("Ch. 7", "Seeing and Filming: Pooling Blind Spots and Diffusion Generation", <ch7-start>, items: (
    ("sec", "7.1  Image Patching and Irreversible Spatial Order Loss", <ch7-s1>),
    ("sec", "7.2  Diffusion Variance Conservation & Joint Audio-Video DiT", <ch7-s2>),
    ("Lab", "Pooling Blind-Spot Math & Spatial Orientation Probes", <ch7-lab>),
    ("sec", "Chapter Summary / Exercises", <ch7-review>),
  ))
  #v(3pt)

  #toc-chapter("Ch. 8", "Drawing Boundaries for Agents: Permissions, Watermarks, and Division of Labor", <ch8-start>, items: (
    ("sec", "8.1  Least-Privilege Intersection & Prompt-Injection Defense", <ch8-s1>),
    ("sec", "8.2  Green-List Statistical Watermarks & Failure Boundaries", <ch8-s2>),
    ("sec", "8.3  The Human-AI Time Ledger & Authorship Boundaries", <ch8-s3>),
    ("Lab", "Least-Privilege Sandbox Audit & Personal Time Ledger", <ch8-lab>),
    ("sec", "Chapter Summary / Exercises", <ch8-review>),
  ))

  #v(3pt)
  #line(length: 100%, stroke: 0.6pt + c-sci-light)
  #v(2pt)
  #toc-front-row("Appendix A  Atlas of 20 Micro-Theorems & Engineering Criteria", <app1-start>)
  #toc-front-row("Appendix B  Solutions & Method Reviews (Chapters 1–8)", <app2-start>)
  #toc-front-row("Epilogue  After Doing the Math, Stay in the Driver's Seat", <epilogue-start>)
]

// ----------------------------------------------------------------------------
// Preface: Page numbering starts at 1
// ----------------------------------------------------------------------------
#counter(page).update(1)
#current-chapter.update("Preface: When Intuition Runs Out")
#show-footer.update(true)

#page[
  #metadata("preface") <preface-start>
  #set text(size: 10.3pt)
  #set par(leading: 0.76em)
  #block(below: 2pt)[
    #grid(
      columns: (1fr, 44mm),
      column-gutter: 8pt,
      align: horizon,
      [
        #box(fill: c-sci-blue, radius: 2pt, inset: (x: 8pt, y: 3.0pt))[
          #text(font: f-sans, size: 9.6pt, fill: white, weight: "bold", tracking: 0.8pt)[PREFACE]
        ]
        #v(1.5mm)
        #text(font: f-display, size: 18pt, weight: "bold")[When Intuition Runs Out]
      ],
      align(center + horizon)[
        #side-figure("../assets/characters_v3_sketch/avatar_QW_sticker.png", caption: "Qwen · Calculation Mode", max-h: 23mm)
      ],
    )
    #v(1mm)
    #line(length: 100%, stroke: 0.8pt + c-sci-light)
  ]

  #spread-block(
    side: "right",
    main: [
      #block(breakable: false, sticky: true, above: 8.5pt, below: 5pt)[#text(font: f-sans, size: 11.2pt, fill: c-sci-blue, weight: "bold", hyphenate: false)[1. Why Use High-School Math as a Microscope?]]
      #block(width: 100%, above: 4pt, below: 5pt)[Anyone who uses modern AI runs into puzzling contradictions. A model capable of Olympiad math miscounts the `r`'s in `strawberry`. Drop a key number into a 200,000-word report and the model overlooks it, even when the window is nowhere near full. Ask a question with a gentle nudge—"I think B is right, don't you?"—and it agrees with a wrong answer.]
      #block(width: 100%, above: 4pt, below: 5pt)[Rules of thumb alone cannot distinguish accidental glitches from hard mathematical and physical limits. Why does lengthening a prompt 10-fold push attention prefill compute up nearly 100-fold? Why does a 671B sparse model stream rapidly in the cloud yet refuse to fit on an 80 GB workstation GPU? Cracking open this black box takes no advanced calculus: high-school #strong[dot products, logarithms, set intersections, and binomial probability] give us a sharp microscope.]
    ],
    sidebar: [
      #info-card(glyph: "T", title: "Three Steps per Theorem")[
        First read what question it answers. Next, cover the proof and derive the 2–4 line argument yourself. Finally, plug in extreme edge values to see where its assumptions break.
      ]
    ]
  )

  #block(breakable: false, sticky: true, above: 10pt, below: 4.5pt)[#text(font: f-sans, size: 11.2pt, fill: c-sci-blue, weight: "bold", hyphenate: false)[2. Roadmap: Observable Phenomena to Mathematical Bounds]]
  #block(width: 100%, above: 2pt, below: 4pt)[Each chapter starts from a real-world symptom you can observe in everyday AI tools and derives the exact equation or inequality behind it:]

  #renjiao-table(
    columns: (33%, 55%, 12%),
    inset-y: 2.2pt,
    headers: ("Observable AI Phenomenon", "Underlying Mechanism & Bound", "Chapter"),
    [Miscounting `strawberry` & high non-English token bills], [BPE compression ratio, inflation factor $c_("tok")$, and chord-length identity], [Ch. 1],
    ["Lost in the middle" & slow long-prompt responses], [Convex-combination bounds, $O(L^2 d)$ prefill wall, and KV-cache compression], [Ch. 2],
    [Different phrasing on every run, or greedy text loops], [Softmax temperature scaling and Top-$p$ nucleus truncation], [Ch. 3],
    [A 671B model running fast per step yet needing multi-GPU clusters], [Power-law scaling, GPU Roofline bandwidth wall, and MoE decoupling], [Ch. 4],
    [Sycophantic agreement or over-refusing harmless prompts], [Sycophancy reversal threshold, false refusal rate (FRR), and alignment tax], [Ch. 5],
    [Long reasoning helps, yet 3-model voting fails on traps], [Verified $"Pass"@k$ vs. unverified majority-vote bifurcation at $p = 0.5$], [Ch. 6],
    [Mixing up left/right in images or audio-visual drift in video], [Irreversible pooling permutation invariance and joint audio-video DiT], [Ch. 7],
    [Indirect prompt injection, watermarks & rework traps], [Least-privilege intersection, $2^(-k)$ watermark bounds, and net time savings], [Ch. 8],
  )

  #block(breakable: false, sticky: true, above: 9pt, below: 4.5pt)[#text(font: f-sans, size: 11.2pt, fill: c-sci-blue, weight: "bold", hyphenate: false)[3. Unit Conventions]]
  #block(width: 100%, above: 2pt, below: 0pt)[To keep mental math clean, parameters are measured in billions ($1"B" = 10^9$). GPU memory uses $1"GB" approx 10^9$ bytes for quick back-of-the-envelope budgeting (hardware specs may also use binary GiB), total compute work uses GFLOP ($10^9$ floating-point operations), and throughput uses TFLOPS ($10^(12)$ operations/s). Once you can run these numbers yourself, you stay in the driver's seat.]
]
