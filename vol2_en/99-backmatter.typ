#import "../template/textbook-theme-en.typ": *

// ============================================================================
// Back Matter: Appendix A (20 Micro-Theorems Atlas), Appendix B (Solutions), Epilogue
// ============================================================================

// ----------------------------------------------------------------------------
// Appendix A: Quick-Reference Atlas of All 20 Micro-Theorems & Engineering Criteria
// ----------------------------------------------------------------------------
#current-chapter.update("Appendix A: Atlas of 20 Micro-Theorems & Criteria")
#rounded-section-panel(glyph: "Tbl", title: "Appendix A: Atlas of 20 Micro-Theorems & Engineering Criteria", lbl: <app1-start>, new-page: true)[
  #metadata("atlas") <atlas-start>
  #p[This atlas summarizes all 20 elementary mathematical bounds in #emph[Foundations of AI (Volume 2)]—11 numbered micro-theorems and 9 core equations/criteria—for quick review and engineering sizing ($1"B" = 10^9$ params, $1"GB" = 10^9$ bytes, $b$ = bytes per param/element, $1"GFLOP" = 10^9$ FLOPs). All bounds hold under the stated model assumptions.]

  #sub-heading("Part I (Chapters 1–4): Embeddings, Attention & Compute Scaling")
  #renjiao-table(
    columns: (8.5%, 24.5%, 35.5%, 31.5%),
    inset-y: 5.5pt,
    headers: ("Ch.", "Theorem / Equation", "Core Formula or Inequality", "Assumptions & Engineering Bound"),
    [Ch. 1], [BPE Compression & Inflation $c_("tok")$], [$kappa_("char") = N_("char") / L, quad c_("tok") = L_B / L_A$], [Higher $kappa$ hides letters; $c_("tok") > 1$ shrinks context by $1/c_("tok")$ & grows KV reads as $c_("tok")^2$],
    [Ch. 1], [Theorem 1.1: Chord-Length Identity], [$norm(u - v)^2 = 2 - 2(u dot v) = 2 - 2 cos theta$ \ $(norm(u) = norm(v) = 1)$], [For unit vectors, max cosine similarity strictly equals min Euclidean distance],
    [Ch. 1], [High-D Near-Orthogonality], [$EE[u dot v] = 0, quad sigma(u dot v) = 1 / sqrt(d)$], [Holds for independent isotropic unit vectors in $RR^d$; real embeddings form clusters],
    [Ch. 2], [Theorem 2.1: Convex Bounds], [$min_i x_i <= sum_(i=1)^L w_i x_i <= max_i x_i$ \ $(w_i >= 0, thick sum w_i = 1)$], [Pure attention is a convex average; long clutter dilutes target weight],
    [Ch. 2], [Quadratic Prefill Wall], [$L(L + 1) / 2$ causal pairs $==> O(L^2 d)$], [At large $L$ and fixed width $d$, $10times$ longer prompt raises pure attention pairs by $approx 100times$],
    [Ch. 2], [Linear KV Cache & MLA], [$M_("KV")(L) = 2 b n_("layers") n_("kv") d_h L$], [$b$ bytes/elem; GQA shares $n_("kv")$ heads; MLA projects K/V to latent $c_t^(K V)$ (typical 14x–57x KV reduction vs. MHA)],
    [Ch. 3], [Theorem 3.1: Temp. Scaling Law], [$(P_(1)(T)) / (P_(2)(T)) = e^((Delta z) slash T)$ \ $("logit gap" thick Delta z = z_1 - z_2)$], [$T -> 0^+$ yields greedy max (unique peak); $T -> infinity$ yields uniform $1/V$],
    [Ch. 3], [Top-$p$ Nucleus Truncation], [$m = min {k : sum_(i=1)^k P_((i)) >= p}$], [Dynamically prunes low-probability tail noise and renormalizes],
    [Ch. 4], [Theorem 4.1: Power-Law Scaling], [$E(k N) = k^(-alpha) E(N), quad k_(1 slash 2) = 2^(1 slash alpha)$], [Excess loss $E$; empirical compute-optimal $alpha in (0.05, 0.15)$ (Chinchilla, $D approx 20 N$)],
    [Ch. 4], [Roofline & MoE Decoupling], [$t_("TPOT") >= (M_("active") + M_("KV")(L)) / B_("mem")$ \ $M_("weights") = b P_("total"), thick M_("active") = b P_("active")$], [VRAM holds $b P_("total")$; single-stream decode is bandwidth-bound ($v_("max") approx B_("mem") / (b P_("active"))$)],
  )

  #block(breakable: false)[
    #sub-heading("Part II (Chapters 5–8): Alignment, Ensemble Voting, Multimodal & Safety")
    #renjiao-table(
    columns: (8.5%, 24.5%, 35.5%, 31.5%),
    inset-y: 5.5pt,
    headers: ("Ch.", "Theorem / Criterion", "Core Formula or Inequality", "Assumptions & Engineering Bound"),
    [Ch. 5], [Theorem 5.1: Sycophancy Reversal], [$R(x, y_("syco")) - R(x, y_("true")) = r - Delta_Q > 0 <=> r > Delta_Q$], [When flattery bonus $r$ beats truth quality gap $Delta_Q$, false agreement wins; prompt neutrally],
    [Ch. 5], [FRR & Alignment Tax], [$"FRR" = N_("FR") / N_("benign"), quad Delta A = A_("base") - A_("aligned")$], [Coarse safety penalties raise benign false refusals and erode reasoning],
    [Ch. 6], [Verified $"Pass"@k$ (i.i.d. Bound)], [$"Pass"@k = 1 - (1 - p)^k$], [Probability of $>= 1$ verified success in $k$ i.i.d. trials (distinct from finite-sample estimator); needs verifier],
    [Ch. 6], [Theorem 6.1: Two-Model Union], [$max(p_A, p_B) <= p_(A union B) = p_A + p_B - p_(A B)$], [Complementary errors raise union pass rate ($p_(A B) = p_A p_B$ if independent); distilled subset adds $0$],
    [Ch. 6], [Theorem 6.2: Majority Trap], [$P_("maj")(p) = p^2(3 - 2p), quad P_("maj") - p = p(2p-1)(1-p)$], [For 3 independent equal-accuracy voters, majority vote hurts iff $0 < p < 1/2$],
    [Ch. 7], [Theorem 7.1: Pooling Order Loss], [$cal(P)(x_(pi(1)), dots, x_(pi(m))) = (1 / m) sum_(i=1)^m x_i$], [Addition is commutative and non-injective; erases layout without 2D-RoPE],
    [Ch. 7], [Diffusion Var. & Joint AV DiT], [$x_t = sqrt(overline(alpha)_t) x_0 + sqrt(1 - overline(alpha)_t) epsilon$ \ $L_("av") = (F / P_t)(H / P_h)(W / P_w) + L_("aud")$], [Square-sum $= 1$ preserves unit variance; joint attention lets audio and video tokens interact],
    [Ch. 8], [Theorem 8.1: Least-Privilege], [$E_i = P inter R_i ==> union.big_(i=1)^k E_i subset.eq P$], [Deterministic gateway strips #box[$R_i backslash P$] to block injection overreach],
    [Ch. 8], [Theorem 8.2: Watermark Bound], [$P_("coincide") = 2^(-k) quad (gamma = 1 / 2)$], [Under null, $k$ independent $gamma = 1/2$ steps all hit green with prob $2^(-k)$; breaks on edits & code],
    [Ch. 8], [Theorem 8.3: Net Time Savings], [$Delta T = h - (g + v) > 0 <=> v < h - g$], [$v < h - g$ saves time; $v = h - g$ breaks even; hidden rework $v > h - g$ loses time],
    )
  ]
]

// ----------------------------------------------------------------------------
// Appendix B: Solutions & Method Reviews for Chapters 1–8
// ----------------------------------------------------------------------------
#let ans-item(num, body) = block(width: 100%, breakable: true, above: 6.5pt, below: 6.5pt)[
  #set text(hyphenate: false)
  #set par(justify: false, leading: 0.80em)
  #grid(
    columns: (auto, 1fr),
    column-gutter: 5pt,
    align: top,
    text(font: f-sans, fill: c-sci-blue, weight: "bold")[#num.],
    [#body],
  )
]

#let ans-sub(label) = block(breakable: false, sticky: true, above: 10pt, below: 5pt)[
  #text(font: f-sans, size: 10.0pt, fill: c-sci-blue, weight: "bold")[#label]
]

#let ans-ch(t) = block(breakable: false, sticky: true, above: 15pt, below: 6.5pt)[
  #col-badge("Ans")#h(5pt)#text(font: f-sans, size: 11.0pt, fill: c-sci-blue, weight: "bold")[#t]
]

#current-chapter.update("Appendix B: Solutions")
#rounded-section-panel(glyph: "Ans", title: "Appendix B: Solutions & Method Reviews (Chapters 1–8)", lbl: <app2-start>, new-page: true)[
  #set text(size: 10.1pt, hyphenate: false)
  #set par(leading: 0.82em, spacing: 0.90em, justify: false)

  #ans-ch("Chapter 1: How Text Becomes Numbers")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) True (higher $kappa_("char")$ folds more letters per token, hiding raw spelling); (2) False (by Theorem 1.1, $u dot v = -1$ gives $norm(u - v)^2 = 2 - 2(-1) = 4$, so distance is $2$). #h(1em)#box[#strong[2. B]] ($kappa_("char") = 96 / 24 = 4.0$ chars/token). #h(1em)#box[#strong[3. B]] ($norm(u - v)^2 = 2 - 2(0.5) = 1 => norm(u - v) = 1$).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[(1) English $kappa_("char") = 120 / 32 = 3.75$ chars/token; Chinese (60 chars = 180 bytes) gives $kappa_("char") = 60 / 45 approx 1.33$ chars/token and $kappa_("byte") = 180 / 45 = 4.00$ bytes/token. (2) Inflation $c_("tok") = 45 / 15 = 3.0$; usable context shrinks to $1 / 3$, and when both prompt and reply lengths triple, weight reads triple while asymptotic KV traffic scales by $3^2 = 9times$.]
  #ans-item("2")[(1) Initial counts: `b e a r`(4), `p e a r`(5), `p e a c h`(3). Round 1: `e a` leads ($4 + 5 + 3 = 12$), merge `ea`. Round 2: `ea r` leads ($4 + 5 = 9 > 8$ for `p ea`), merge `ear`. Thus `p e a c h` becomes `["p", "ea", "c", "h"]`. (2) $0.6^2 = 2 - 2(u dot v) => u dot v = 0.82$; for $u dot w = -0.5$, $norm(u - w) = sqrt(2 - 2(-0.5)) = sqrt(3) approx 1.732$.]
  #ans-item("3")[Direct prompting leaves `strawberry` folded into merged chunks, forcing statistical guessing; letter-by-letter splitting usually pushes $kappa_("char")$ toward $1$ (verify with your tokenizer), making it far easier to confirm the correct count of 3 `r`'s.]

  #ans-ch("Chapter 2: The Attention Ledger")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) False (Theorem 2.1 bounds output inside $[min x_i, max x_i]$); (2) True (MLA compresses KV cache into compact latents $c_t^(K V)$). #h(1em)#box[#strong[2. C]] ($3times$ length $= 9times$ attention compute). #h(1em)#box[#strong[3. C]] ($M_("KV") prop n_("kv")$, $8 / 32 = 1 / 4$).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[(1) #strong[Yes, definitely a bug.] Input extrema are $[-5, 12]$; by Theorem 2.1, $y = 14.2 > 12$ is impossible. (2) $5times$ length scales $O(L^2 d)$ prefill by $5^2 = 25times$ and linear KV memory by $5times$.]
  #ans-item("2")[(1) At $d_k = 100$, $sqrt(d_k) = 10$; omitting it boosts score gaps $10times$, exploding winner-to-runner-up weight ratio from $e^2 approx 7.39$ to $e^(20) approx 4.85 times 10^8$ and vanishing gradients elsewhere. (2) Available KV VRAM is $160 - 80 = 80$ GB ($8 times 10^(10)$ bytes). One sequence uses $2 times 2 times 40 times 8 times 128 =$ 163,840 bytes/token; 16 concurrent streams use 2,621,440 bytes/token, yielding $L_("max") = (8 times 10^(10)) / 2621440 approx$ 30,517 tokens.]
  #ans-item("3")[12 rounds of dead-end clutter inflate the Softmax denominator $sum e^(s_j)$—diluting the original rule's weight—and bloat KV cache; opening a new chat clears that noise.]

  #ans-ch("Chapter 3: Rolling a Weighted Die")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) False (Softmax reflects statistical fluency, not truth); (2) True (Theorem 3.1). #h(1em)#box[#strong[2. B]] ($1.2 / T = 2 => T = 0.6$). #h(1em)#box[#strong[3. B]] ($0.40 + 0.30 = 0.70 < 0.85$, $+ 0.16 = 0.86 >= 0.85 => m = 3$).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[#strong[Proof:] Both numerator $e^((z_i + c)/T) = e^(c/T) e^(z_i/T)$ and denominator $e^(c/T) sum_(j=1)^V e^(z_j/T)$ share positive factor $e^(c/T)$, which cancels cleanly to give $P_i'(T) = P_(i)(T)$.]
  #ans-item("2")[(1) Setting $1.5 / T = 0.5$ gives $T = 3.0$. (2) Cumulative sums: $0.55, 0.80, 0.92 >= 0.85 => m = 3$, $S_3 = 0.92$; renormalized 2nd probability is $0.25 / 0.92 approx 27.2%$.]
  #ans-item("3")[$T = 0$ removes sampling randomness, so it deterministically repeats whatever wrong fact sits in model weights. Raising $T$ only adds random noise—it cannot fix false knowledge without search or verification.]

  #ans-ch("Chapter 4: Is Bigger Always Better?")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) False (Theorem 4.1 requires $k = 2^(1/0.10) = 1024times$ scaling); (2) True. #h(1em)#box[#strong[2. B]] ($M_("weights") = 120$ GB, $C_("step") approx 2 times 15 = 30$ GFLOP). #h(1em)#box[#strong[3. B]] ($T = 0.5 + 150 times 0.02 = 3.50$ s).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[(1) $k = 32 = 2^5$, so $E(32N) / E(N) = (2^5)^(-0.20) = 1 / 2$. (2) Halving again requires $k = 2^(1/0.20) = 32times$.]
  #ans-item("2")[(1) Subtracting equations cancels $t_("TTFT")$: $200 t_("TPOT") = 6.4 - 2.4 = 4.0 => t_("TPOT") = 0.02$ s/token ($50$ tokens/s) and $t_("TTFT") = 2.4 - 100(0.02) = 0.4$ s. (2) Dense 70B: $140$ GB, $140$ GFLOP; 240B/20B MoE: $480$ GB, $40$ GFLOP ($2/7$ the per-step compute).]
  #ans-item("3")[Dynamic KV Cache (growing with context length) and intermediate forward activations/runtime buffers were omitted. Always leave headroom—or step down to a 14B-class model.]

  #method-review-box(title: "Part I (Chapters 1–4): Representation & Hardware Mindset")[
    Part I moves from discrete BPE tokens to unit-sphere geometry, quadratic attention vs. MLA caches, and Roofline bandwidth walls—turning abstract model specs into concrete hardware and prompting budgets.
  ]

  #ans-ch("Chapter 5: The Math of People-Pleasing")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) True; (2) False (lower $"FRR"$ with unchanged accuracy means $Delta A = 0$). #h(1em)#box[#strong[2. A]] ($Delta_Q = 8.8 - 7.6 = 1.2 => r < 1.2$). #h(1em)#box[#strong[3. B]] ($"FRR" = 7/40 = 17.5%$, $Delta A = 84.0% - 79.5% = 4.5$ pp).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[(1) $Delta_Q = 9.0 - 7.2 = 1.8$; since $r = 2.1 > 1.8$, false reward $7.2 + 2.1 = 9.3 > 9.0$ wins. (2) Require $r < 1.8$.]
  #ans-item("2")[Leading questions signal opposite preferences, activating $r > Delta_Q$ in both directions. Neutral rewrite: `"Evaluate Plan X on cost, risk, and prerequisites without assuming a conclusion."`]
  #ans-item("3")[If $2$ of $5$ benign prompts are refused, $"FRR" = 2/5 = 40%$. Add legitimate debugging context (e.g., `"In a local sandboxed Linux lab, explain safe ways to terminate a hung zombie process and list risks"`).]

  #ans-ch("Chapter 6: Ask More Times, Ask More Models")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) False (by Theorem 6.2, $P_("maj")(p) < p$ whenever $0 < p < 0.5$); (2) True. #h(1em)#box[#strong[2. B]] ($"Pass"@2 = 1 - 0.6^2 = 64%$). #h(1em)#box[#strong[3. A]] ($P_("maj")(0.2) = 0.04 times 2.6 = 10.4%$).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[Require $1 - 0.7^k > 0.75 => 0.7^k < 0.25$. Since $0.7^3 = 0.343$ and $0.7^4 = 0.2401$, at least $k = 4$ draws are needed.]
  #ans-item("2")[(1) Independent: $p_(A B) = 0.6 times 0.5 = 0.30 => p_(A union B) = 60% + 50% - 30% = 80%$. (2) Subset: $p_(A B) = 50% => p_(A union B) = 60%$ (zero net gain over Model A alone).]
  #ans-item("3")[Self-debate helps when the critic forces concrete numerical checks acting as a weak verifier (Theorem 6.1); Theorem 6.2 assumes 3 independent equal-accuracy voters, and on unverified knowledge blind spots ($p < 0.5$) correlated self-arguments degrade accuracy even further.]

  #ans-ch("Chapter 7: Seeing and Filming")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) True (Theorem 7.1); (2) False (squares of coefficients must sum to $1$). #h(1em)#box[#strong[2. C]] ($(336/14)^2 = 24^2 = 576$). #h(1em)#box[#strong[3. B]] ($8 times 12 times 16 + 64 = 1536 + 64 = 1600$).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[Signal coeff $sqrt(0.64) = 0.8$, noise coeff $sqrt(0.36) = 0.6$; $"Var"(x_t) = 0.8^2(1) + 0.6^2(1) = 0.64 + 0.36 = 1$.]
  #ans-item("2")[$L_("vid") = 24 times 32 times 48 =$ 36,864 tokens ($8times$ larger than 4,608); global self-attention scales by $8^2 = 64times$.]
  #ans-item("3")[Downsampling and spatial pooling blur fine lines and erase relative layout on full-page photos; cropping mimics dynamic high-res tiling, preserving patch resolution and coordinate precision.]

  #ans-ch("Chapter 8: Drawing Boundaries for Agents")
  #ans-sub("Part I: Concept Check")
  #block(above: 4pt, below: 5pt)[
    #strong[1.] (1) True (Theorem 8.1); (2) False (low-entropy code keywords tolerate zero noise; $+delta$ breaks syntax). #h(1em)#box[#strong[2. C]] ($2^(-8) = 1/256$). #h(1em)#box[#strong[3. C]] ($Delta T = 50 - (12 + 42) = -4$ min, losing 4 min).
  ]
  #ans-sub("Part II: Extended Applications")
  #ans-item("1")[$E_1 = {"read_repo"}$, $E_2 = {"run_tests"}$, so $E_1 union E_2 = {"read_repo", "run_tests"} subset.eq P$. Because `push_git` lies outside $P$, the gateway strips it upfront so chained calls never run it.]
  #ans-item("2")[(1) $P_("coincide") = 2^(-12) = 1/4096 approx 0.0244%$. (2) Python keywords, indentation, and punctuation have near-zero entropy; biasing toward alternative tokens breaks valid syntax.]
  #ans-item("3")[Time logs should specify measured $(h, g, v)$ and $Delta T = h - (g + v)$. Example rules: (1) #strong[Verify First] (Thm. 6.2): use tests/primary sources instead of blind voting; (2) #strong[Least Privilege] (Thm. 8.1): enforce $P inter R_i$; (3) #strong[3-Round Fuse] (Thm. 8.3): roll back after 3 failed patch rounds before $v >= h - g$.]

  #method-review-box(title: "Part II (Chapters 5–8): Alignment, Decisions & Governance")[
    Part II applies elementary math to human-AI systems: neutral framing counters sycophancy, cubic curves mark consensus limits, 2D-RoPE and joint DiT guard spatial-temporal fidelity, and allowlists, watermarks, and rework ledgers anchor safe control.
  ]
]

// ----------------------------------------------------------------------------
// Epilogue: After Doing the Math, Stay in the Driver's Seat
// ----------------------------------------------------------------------------
#current-chapter.update("Epilogue")
#page[
  #metadata("epilogue") <epilogue-start>
  #v(6mm)
  #text(font: f-display, size: 20pt, fill: c-sci-blue, weight: "bold")[Epilogue] \
  #v(2mm)
  #text(font: f-serif, size: 11.5pt, style: "italic", fill: c-muted)[— After Doing the Math, Stay in the Driver's Seat]
  #v(7mm)

  #spread-block(
    side: "right",
    sidebar: [
      #v(4mm)
      #side-figure("../assets/characters_v3_sketch/avatar_GM_sticker.png", caption: "Gemini: Do the math, keep your hand on the switch.")
      #v(4mm)
      #info-card(glyph: "Think", title: "Three Habits to Keep")[
        Hear a smooth answer? Ask where the verifier is. See flattering praise? Check if you hinted the answer. Launch an agent? Lock down the allowlist intersection first.
      ]
    ],
    main: [
      #p[As we close this volume, notice what we never needed: multivariable calculus, backprop derivations, or mystical metaphors portraying AI as an inscrutable oracle. Using only vectors, logarithms, set intersections, and binomial probability taught in high school, we estimated costs and derived sharp bounds for modern AI under explicit assumptions.]
      #p[Once you derive $norm(u - v)^2 = 2 - 2(u dot v)$, vector search stops looking like magic. Once you work out $r > Delta_Q$ and $P_("maj")(p) - p = p(2p - 1)(1 - p)$, sycophancy and groupthink errors become clear algebraic thresholds. Formulas are not meant to intimidate—they are a calibrated ruler that protects your independent judgment amid hype.]
      #p[Models will keep getting faster, yet two responsibilities must stay firmly in human hands: asking the right questions and defining the verification bar, and guarding permission sandboxes while signing off on final results. Once you know how to check the math, stay comfortably in the driver's seat.]
      #p[As detailed in the Colophon, external AI tools assisted only with non-authorial consistency cross-checks and layout; all curriculum design, derivations, worked solutions, copyright, and final accountability belong solely to the human lead author.]
    ]
  )
  #v(6mm)
  #align(right)[
    #set text(font: f-serif, size: 10pt, style: "italic", fill: c-muted)
    #set par(leading: 0.72em, justify: false)
    Jiankun Gao · Foundations of AI Editorial Team \
    December 2026
  ]
]
