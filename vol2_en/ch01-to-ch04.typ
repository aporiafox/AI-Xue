#import "../template/textbook-theme-en.typ": *

// ============================================================================
// Chapter 1: How Text Becomes Numbers: Tokenization and Embeddings
// ============================================================================

#chapter-opener(
  num: "Chapter 1",
  title: "How Text Becomes Numbers: Tokenization and Embeddings",
  sections: (
    "BPE Tokenization and Character Blind Spots",
    "Embedding Space and the Chord-Length Identity",
  ),
  intro: [A model that solves Olympiad inequalities still miscounts the `r`'s in `strawberry`. Translate a product announcement into a less common language, and the token bill jumps fivefold. The culprit sits at Layer 0: before a network sees a single character, text is folded into integer token IDs and looked up as high-dimensional vectors.],
  img-path: "../assets/characters_v3_sketch/DS_maid_teen.png",
  lbl: <ch1-start>,
)

// ----------------------------------------------------------------------------
// Section 1.1
// ----------------------------------------------------------------------------
#sec-title("Section 1.1", "BPE Tokenization and Character Blind Spots", lbl: <ch1-s1>)

#section-intro-panel(
  scenario: [An API billing log reveals a stark gap: an English product announcement costs 130 input tokens, whereas its translation into a low-resource script consumes 680 tokens. On the same evaluation sheet, a model strong enough to prove algebraic inequalities repeatedly miscounts the `r`'s in `strawberry` and claims `9.11 > 9.9`.],
  questions: (
    [How does BPE fold raw letters into integer token IDs?],
    [Why do compression ratio and token inflation multiply both context and memory costs?],
  ),
  focus: (
    [BPE merges & compression ratio],
    [Embedding lookup table],
    [Token inflation multiplier],
  ),
)

#p[Many everyday AI quirks start before the neural network even runs. Ask a chat model without external tools how many `r`'s appear in `strawberry` or whether `9.11` is larger than `9.9`, and it often answers `2` or `Yes`, respectively. Meanwhile, pasting the exact same paragraph in two different languages can produce wildly different token counts. Both puzzles trace back to the model's front door: tokenization.]

#sub-heading("1. Byte Pair Encoding and Character Blind Spots")
#p[Consider a basic engineering trade-off. Feeding a language model one letter—or one UTF-8 byte—at a time stretches every sentence into a long sequence $L$, driving up attention compute and memory overhead. Yet putting every dictionary word, slang term, and variable name into a giant lookup table explodes the vocabulary size and fails completely on typos or newly coined words.]

#p[Modern models solve this dilemma with #strong[Byte Pair Encoding] (BPE). Starting from single characters or raw UTF-8 bytes, BPE scans a massive training corpus like a greedy builder: whichever adjacent pair of symbols appears together most often gets welded into a new merged token and added to the vocabulary. The algorithm repeats this merge step round after round until the vocabulary reaches a target size $V$ (typically between 32,000 and 152,000 tokens).]

#p[Figure 1.1 shows what happens once frequent pairs weld together. The word `strawberry` collapses into three integer chunks: `["str", "aw", "berry"]`. Layer 0 receives only those three opaque integer IDs, never the ten separate letters—much like feeling sealed LEGO sub-assemblies through a cloth bag without seeing the individual bricks inside. Unless the model explicitly spells the word out step by step, it has to guess how many `r`'s sit inside each chunk. Similarly, `9.11` is commonly split into `["9", ".", "11"]`, while software release logs heavily feature `v9.11` arriving after `v9.9`, inverting ordinary decimal order.]

#blend-figure(
  "../assets/diagrams_en/v2_fig01a_bpe_tokens.png",
  fig-id: "1.1",
  caption: "Subword chunking and token ID mapping under Byte Pair Encoding (BPE).",
  max-h: 96mm,
  max-w: 98%,
)

#p[To measure how tightly a tokenizer packs text—and how integer IDs turn into vectors—let $N_("char")$ denote the character count, $N_("byte")$ the UTF-8 byte count, $L$ the resulting token count, $V$ the vocabulary size, and $d$ the embedding dimension.]

#outline-box(
  glyph: "R",
  title: "Definition & Rule: BPE Compression Ratio and Embedding Lookup",
  stroke-color: c-sci-blue,
)[
  Given text of $N_("char")$ characters ($N_("byte")$ UTF-8 bytes) tokenized into $L$ integer IDs $(t_1, dots, t_L)$ with $t_i in {0, dots, V - 1}$, the character and byte #strong[compression ratios] are defined as (writing $kappa = kappa_("char")$ for short):
  $ kappa_("char") = N_("char") / L, quad kappa_("byte") = N_("byte") / L $
  At Layer 0, each integer $t_i$ selects row $t_i$ from the embedding matrix $E in RR^(V times d)$ to yield the vector $e_(t_i) in RR^d$. Higher $kappa$ shortens sequences and saves compute, but hides more internal spelling inside each token.
]

#p[Read those two ratios as a direct trade-off. A larger $kappa_("char")$ packs more characters into every token, shrinking $L$ so more content fits inside the context window at lower cost. The price sits in the exact same formula: every extra character welded into a single row of $E$ is one more character hidden from direct letter-by-letter inspection.]

#example-box(
  "1.1",
  "Hand-Tracing BPE Merges and Compression Ratio",
  [(1) Suppose a toy corpus contains #box[`l o w`] (5 times), #box[`l o w e s t`] (2 times), #box[`n e w e r`] (6 times), and #box[`w i d e r`] (3 times), starting from single letters with alphabetical tie-breaking. Trace the first two BPE merges. (2) If `strawberry` (10 letters) splits into `["str", "aw", "berry"]`, find its character compression ratio $kappa_("char")$.],
  [(1) Round 1 counts adjacent pairs: `e r` appears $6 + 3 = 9$ times (beating `w e` at 8), so we merge `er`. Round 2 updates #box[`n e w e r`] to #box[`n e w er`] and #box[`w i d e r`] to #box[`w i d er`]. Now `l o` and `o w` tie at 7 occurrences each, and alphabetical order merges `lo`. (2) With 10 letters packed into 3 tokens, $kappa_("char") = 10 / 3 approx 3.33$ chars/token.]
)

#science-walk(
  kind: "Science Walk",
  title: "Ghost Rooms Inside the Vocabulary",
)[
  In February 2023, researchers Jessica Rumbelow and Matthew Watkins spotted a bizarre entry in GPT-2's `r50k_base` vocabulary (zero-indexed): token \#43453, `" SolidGoldMagikarp"`. Sending that single token to the model caused it to ramble incoherently.

  Where did it come from? Years earlier, `"SolidGoldMagikarp"` was a prolific username on a Reddit counting thread. When BPE scanned raw web scrapes to build the vocabulary, the string appeared often enough to earn its own dedicated token. Later, however, data-cleaning pipelines stripped those counting threads out of the final training set.

  The result was an unvisited "ghost room" in embedding matrix $E$: row 43453 kept its random initialization while the rest of the network trained around it. Whenever vocabulary construction and training data drift apart, geometric blind spots appear.
]

#sub-heading("2. Cross-Lingual Token Inflation and Efficiency Multipliers")
#p[Not all scripts receive equal treatment in a fixed vocabulary. Standard English prose typically achieves $kappa_("char") approx 3.5$ to $4.2$ chars/token, grouping three or four letters into one token. By contrast, a common Chinese character takes 3 bytes in UTF-8. An English-centric tokenizer lacking CJK merges breaks 60 Chinese characters (180 bytes) into up to 180 tiny byte pieces, whereas models with CJK-aware vocabularies like Qwen and DeepSeek encode whole phrases such as `"人工智能"` ("artificial intelligence", 4 Chinese chars = 12 UTF-8 bytes) as a single token (Figure 1.1).]

#p[If a baseline language or optimized tokenizer encodes a passage in $L_A$ tokens, and a second language or unoptimized tokenizer encodes the same meaning in $L_B$ tokens, define the #strong[token inflation factor] as $c_("tok") = L_B / L_A$.]

#p[Many users assume $c_("tok") = 3$ only triples the API bill. On real GPU hardware, the slowdown runs much deeper. During token-by-token generation, each step re-reads both the active model weights $M_("active")$ (scaling linearly with output length $times c_("tok")$) and the entire history of cached key-value vectors (KV Cache, $m_("KV")$ bytes per token). When both prompt length $L$ and reply length $N$ expand by $c_("tok")$, the model takes $c_("tok")$ times as many decoding steps, and each step scans a history queue that is $c_("tok")$ times longer—multiplying cumulative KV-cache memory traffic asymptotically by $c_("tok")^2$.]

#outline-box(
  glyph: "R",
  title: [Core Rule: Efficiency Multipliers of Token Inflation $c_("tok")$],
  stroke-color: c-sci-blue,
)[
  When $c_("tok") > 1$ and both input length $L_A$ and output length $N_A$ scale proportionally by $c_("tok")$:
  1. #strong[Effective Context Shrinkage:] Net usable semantic capacity after a fixed-token system prompt $L_("sys")$ shrinks to $1 / c_("tok")$ of baseline, $(L_("max") - L_("sys")) / c_("tok")$.
  2. #strong[Two-Tier Decoding Penalty] (`batch = 1`): Total active-weight reads grow linearly as $c_("tok") N_A M_("active")$. Cumulative historical KV-cache reads across steps $t = 0, dots, N-1$ total $sum_(t=0)^(N - 1) m_("KV")(L + t) = m_("KV")(N L + (N(N - 1)) / 2)$, scaling asymptotically as $c_("tok")^2$ for $N gt.double 1$.
  3. #strong[Prefill Compute Range:] Feed-forward layers scale linearly ($times c_("tok")$) while self-attention pairs scale quadratically ($times c_("tok")^2$), placing total prefill compute growth in $[c_("tok"), c_("tok")^2]$.
]

#p[This rule yields two immediate practical habits: test a short sample in a tokenizer counter before pasting long non-English or code-heavy files, and keep instructions concise in high-$c_("tok")$ languages so extra tokens do not trigger quadratic KV traffic.]

#example-box(
  "1.2",
  [Calculating Token Inflation $c_("tok")$ and Memory Traffic Multipliers],
  [A 4,000-character Chinese technical article splits into 12,000 raw UTF-8 byte tokens under an English-only tokenizer, versus 2,500 tokens under a Chinese-optimized tokenizer. (1) Find the inflation factor $c_("tok")$. (2) Given a nominal window $L_("max") = 128,000$ (ignoring $L_("sys")$), how many characters fit under each tokenizer? (3) For single-stream generation with $N gt.double 1$, how do weight reads, historical KV reads, and prefill compute scale?],
  [(1) $c_("tok") = 12000 / 2500 = 4.8$. (2) The optimized tokenizer averages $kappa_("char") = 4000 / 2500 = 1.6$ chars/token, fitting 128,000 $times 1.6 =$ 204,800 characters; the byte-level tokenizer cuts that to $204800 / 4.8 approx$ 42,667 characters. (3) Scaling both input and output by 4.8 multiplies weight reads by $4.8times$, asymptotic historical KV reads by $4.8^2 = 23.04times$, and prefill compute by a factor in $[4.8, 23.04]$.]
)

// ----------------------------------------------------------------------------
// Section 1.2
// ----------------------------------------------------------------------------
#sec-title("Section 1.2", "Embedding Space and the Chord-Length Identity", lbl: <ch1-s2>)

#section-lead(
  [Once 100,000+ tokens map into thousands of dimensions, how does a search engine decide that "tabby" sits close to "cat" and far from "skillet"—and why must every vector be scaled onto the unit hypersphere before comparing distances?],
  focus: (
    [Unit hypersphere normalization],
    [Theorem 1.1: Chord-length identity],
    [High-dimensional near-orthogonality],
  ),
)

#sub-heading("1. The Unit Hypersphere and Chord-Dot-Product Identity")
#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig01b_cosine_circle.png",
  fig-id: "1.2",
  caption: "Cosine similarity and Euclidean chord length on the unit circle.",
)[
  #p[Raw embedding vectors pulled from matrix $E$ differ not only in direction, but also in length (norm $norm(a)$). Frequent words or filler tokens often grow longer vectors during training purely from receiving more gradient updates. Measuring straight-line distance directly would make two synonyms look far apart simply because one arrow is longer than the other.]
  #p[To isolate pure semantic direction, retrieval systems apply #strong[$L_2$ normalization]: dividing each vector by its own length, $u = a / norm(a)$ and $v = b / norm(b)$. Every normalized vector has length 1 and lands on the surface of a high-dimensional unit hypersphere (shown in 2D cross-section in Figure 1.2). On that sphere, cosine similarity simplifies to a plain dot product $cos theta = u dot v$.]
]

#p[The following theorem answers a central question in vector search: once vectors lie on the unit sphere, how does finding the nearest neighbor by straight-line Euclidean chord relate to maximizing their dot product?]

#theorem-box(
  "Theorem 1.1: Unit-Vector Chord-Length Identity",
  [Let unit vectors $u, v in RR^d$ satisfy $norm(u) = norm(v) = 1$ with angle $theta$ between them. Their squared Euclidean chord length and dot product satisfy:
  $ norm(u - v)^2 = 2 - 2 (u dot v) = 2 - 2 cos theta $
  When orthogonal ($u dot v = 0$), chord length is $sqrt(2)$; when aligned ($u dot v = 1$), it is 0; when opposite ($u dot v = -1$), it reaches the diameter 2.],
  proof: [Expand the squared Euclidean norm via the dot product: $norm(u - v)^2 = (u - v) dot (u - v) = norm(u)^2 + norm(v)^2 - 2(u dot v)$. Substituting $norm(u)^2 = 1$ and $norm(v)^2 = 1$ yields $norm(u - v)^2 = 2 - 2(u dot v)$. Applying $u dot v = norm(u) norm(v) cos theta = cos theta$ gives $norm(u - v)^2 = 2 - 2 cos theta$. Plugging in $u dot v = 0, 1, -1$ gives chord lengths $sqrt(2), 0, 2$.],
  tip: [To count letters or compare decimals reliably, separate characters with hyphens—which usually pushes $kappa_("char")$ toward $1$ (verify with a tokenizer)—or invoke a code interpreter. For vector search, strip conversational filler ("Could you please tell me...") and use direct declarative statements to raise $u dot v$.],
)

#p[This two-line identity drives real-world retrieval speed. Computing Euclidean distances $norm(u - v)$ across a million documents requires subtracting, squaring, summing, and taking a final square root across all coordinates. Because $2 - 2(u dot v)$ decreases strictly as $u dot v$ rises, once documents are $L_2$-normalized at indexing time, nearest-neighbor search reduces to finding the largest dot product—a single batched matrix multiplication tailor-made for GPUs.]

#sub-heading("2. Near-Orthogonal Capacity in High Dimensions")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 92mm,
  img-path: "../assets/diagrams_en/n_v2_ch01_highdim_ortho.png",
  fig-id: "1.3",
  caption: "Concentration of dot products for random unit vectors across dimensions.",
)[
  #p[If every token in a 100,000-token vocabulary gets a direction, won't all those arrows crowd together and interfere? Our 2D and 3D intuition misleads us here. In 2D, at most 2 perpendicular axes fit through the origin; in 3D, at most 3.]
  #p[In thousands of dimensions, geometry opens up dramatically. For two independent isotropic random unit vectors in $RR^d$, the expected dot product is 0 and its standard deviation shrinks as $sigma = 1 / sqrt(d)$ (Figure 1.3). At a typical hidden size $d = 4096$, $sigma = 1 / 64 approx 0.0156$, clustering almost every pair near $90 degree$. While trained word embeddings cluster by topic (fruits near fruits) and include outliers, high-dimensional space offers vast near-orthogonal capacity to pack distinct concepts without collision.]
]

#side-note(kind: "Think")[
  If two $L_2$-normalized word vectors meet at $60 degree$, what is their exact straight-line chord length $norm(u - v)$? (Hint: compute $cos 60 degree$ first.)
]

#example-box(
  "1.3",
  "Chord Length and Dot Product on a 2D Semantic Slice",
  [On the unit circle, let "cat" be $u = (0.8, 0.6)$, "tabby" be $v = (0.6, 0.8)$, and "skillet" be $w = (-0.6, 0.8)$. (1) Verify all three are unit vectors. (2) Compute $u dot v$ and $u dot w$. (3) Use Theorem 1.1 to find $norm(u - v)$ and $norm(u - w)$.],
  [(1) Each squared norm equals $0.8^2 + 0.6^2 = 0.64 + 0.36 = 1$. (2) $u dot v = 0.48 + 0.48 = 0.96$; $u dot w = -0.48 + 0.48 = 0$ (orthogonal). (3) $norm(u - v) = sqrt(2 - 2 times 0.96) = sqrt(0.08) approx 0.283$; $norm(u - w) = sqrt(2 - 0) = sqrt(2) approx 1.414$.]
)

// ----------------------------------------------------------------------------
// Hands-On Lab 1
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "1", title: "Hand-Tracing BPE Merges & Letter-Splitting Tests", lbl: <ch1-lab>)

#lab-sub("Track A: Paper-and-Pencil Derivation")
#p[1. Write down the initial 12-token sequence `a b a c a b a d a b a c`.]
#p[2. Count adjacent pairs and merge the most frequent pair (breaking ties alphabetically) for 3 rounds.]
#p[3. Record the merged token and sequence length $L$ after each round, then calculate $kappa_("char")$ after Round 3.]

#lab-sub("Track B: Controlled Empirical Probe")
#p[With web search and code tools disabled, open fresh chats for the three tests below:]

#renjiao-table(
  columns: (18%, 46%, 36%),
  headers: ("Group", "Test Prompt (Keep All Else Equal)", "Observation & Calculation"),
  [Control A], [`How many r's in strawberry? Answer with a number only.`], [Observe if merged tokens cause miscounting],
  [Split Group B], [`How many r's in s-t-r-a-w-b-e-r-r-y?`], [Hyphens usually push $kappa_("char") -> 1$ (verify tokens); record accuracy gain],
  [Bilingual C], [Compare token counts of `"人工智能通识教材"` ("AI Literacy Textbook" in Chinese, 8 chars) vs. `"AI Literacy Textbook"`], [Compute the relative inflation factor $c_("tok")$],
)

// ----------------------------------------------------------------------------
// Chapter 1 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 1 Summary", lbl: <ch1-review>, new-page: false)[
  #p[Models convert text into integer token IDs via BPE before mapping them into vectors—and onto a unit hypersphere once $L_2$-normalized. Compression ratio, token inflation, and the chord-length identity explain both spelling blind spots and vector search efficiency.]
  #renjiao-table(
    columns: (20%, 34%, 46%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [BPE Compression], [Higher compression lets models read letters better], [Higher $kappa_("char") = N_("char") / L$ saves context, but hides more internal spelling],
    [Token Inflation], [Language choice only affects per-token billing], [When $c_("tok") > 1$, context shrinks by $1 / c_("tok")$ and KV reads grow as $c_("tok")^2$],
    [Embedding Matrix], [Any token in the vocabulary is safe to use], [Untrained entries like `SolidGoldMagikarp` remain anomalous blind spots],
    [Chord Identity], [Cosine similarity and Euclidean distance are unrelated], [$norm(u - v)^2 = 2 - 2(u dot v)$ makes them strictly equivalent on unit spheres],
    [High-D Orthogonality], [More dimensions cause concepts to collide], [Dot-product std dev shrinks as $1 / sqrt(d)$, leaving vast near-orthogonal room],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [In a BPE tokenizer, a larger character compression ratio $kappa_("char") = N_("char") / L$ folds more letters into each token, generally making raw letter-counting harder for the model.])
  #tf-q("2", [For unit embedding vectors $u, v in RR^d$ with $norm(u) = norm(v) = 1$, when $u$ and $v$ point in opposite directions ($u dot v = -1$), their Euclidean distance equals $sqrt(2)$.])
  #mc-q("2", [A 96-character English passage splits into 24 BPE tokens. Its character compression ratio $kappa_("char")$ is:], [0.25 chars/token], [4.0 chars/token], [12.0 chars/token], [72.0 chars/token])
  #mc-q("3", [If two unit embeddings satisfy $u dot v = 0.5$, Theorem 1.1 gives their Euclidean distance $norm(u - v)$ as:], [0.5], [1], [$sqrt(2)$], [$sqrt(3)$])

  #practice-sub("Part II: Extended Applications")
  #p[1. A 120-character English passage uses 32 tokens. Its 60-character Chinese translation (3 UTF-8 bytes per character) uses 45 tokens under the same tokenizer. (1) Compute English $kappa_("char")$, plus Chinese $kappa_("char")$ and $kappa_("byte")$. (2) If an optimized Chinese tokenizer encodes that translation in 15 tokens, find the inflation factor $c_("tok")$ of the unoptimized tokenizer and explain its impact on effective context and single-stream KV traffic.]
  #p[2. (1) A corpus contains `b e a r` (4), `p e a r` (5), and `p e a c h` (3), initialized as single letters. After two greedy highest-frequency merges, how is `p e a c h` segmented? (2) Unit vectors $u, v$ satisfy $norm(u - v) = 0.6$; find $u dot v$. If unit vector $w$ has $u dot w = -0.5$, find $norm(u - w)$.]
  #p[3. Try it yourself: with web and code tools turned off, ask an AI in a fresh chat: `"How many r's in strawberry? Number only."` Then open a new chat and ask: `"First spell out strawberry letter by letter, then count the r's."` Record both outcomes and explain the difference via BPE compression.]
]

// ============================================================================
// Chapter 2: The Attention Ledger: Causal Masks and the Quadratic Wall
// ============================================================================

#chapter-opener(
  num: "Chapter 2",
  title: "The Attention Ledger: Causal Masks and the Quadratic Wall",
  sections: (
    "Causal Attention and Convex-Combination Bounds",
    "The Quadratic Wall, KV Cache, and MLA Compression",
  ),
  intro: [Paste a massive document into a chat window and ask about a detail buried in the middle—the model often misses it even when the window is far from full. Why? Transformers have no separate memory bank: every new token recomputes a weighted average over history and stores past key-value states in GPU VRAM.],
  img-path: "../assets/characters_v3_sketch/KM_moonshot_teen.png",
  lbl: <ch2-start>,
)

// ----------------------------------------------------------------------------
// Section 2.1
// ----------------------------------------------------------------------------
#sec-title("Section 2.1", "Causal Attention and Convex-Combination Bounds", lbl: <ch2-s1>)

#section-intro-panel(
  scenario: [After pasting a 120,000-word engineering manual into a long-context chat, a benchmark log flags a classic failure: the model quotes page 1 and the final conclusion accurately, yet misses a threshold buried on page 42—even though the context meter shows plenty of capacity left.],
  questions: (
    [Why do we divide attention dot products by $sqrt(d_k)$?],
    [Why can a pure attention layer never exceed the min/max range of past features?],
  ),
  focus: (
    [Causal mask & scaled dot product],
    [Theorem 2.1: Convex bounds],
    [Mid-context weight dilution],
  ),
)

#p[In "needle-in-a-haystack" tests, placing a secret code at the start or end of a long document yields near-perfect recall, while burying it between 30% and 70% creates a U-shaped accuracy dip ("lost in the middle"). To see why clues fade even inside an uncrowded window, we examine the single-step attention formula.]

#sub-heading("1. Query-Key-Value Matching and the Causal Mask")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 88mm,
  img-path: "../assets/diagrams_en/v2_fig02a_causal_mask.png",
  fig-id: "2.1",
  caption: "Lower-triangular causal attention weight matrix.",
)[
  #p[Self-attention assigns three vectors to each step: the current #strong[Query] $q_t$ acts like a search slip asking what information is needed now; each earlier position's #strong[Key] $k_i$ acts like a folder index label; and its #strong[Value] $v_i$ holds the semantic payload inside that folder.]
  #p[Why is only the lower-left triangle colored in Figure 2.1? When generating token $t$, future tokens $t+1, t+2, dots$ do not exist yet—the model cannot peek ahead. During parallel training across all $L$ positions, engineering sets every upper-triangular entry ($i > t$) to $-infinity$. Because $e^(-infinity) = 0$, future weights vanish cleanly, leaving only $1 <= i <= t$. This barrier is the #strong[causal mask].]
]

#p[Before applying Softmax, dot products $q_t dot k_i$ are divided by $sqrt(d_k)$, where $d_k$ is the head dimension. If components of $q_t$ and $k_i$ are independent with mean 0 and variance 1, summing $d_k$ products yields variance $d_k$ and standard deviation $sqrt(d_k)$. Without scaling when $d_k = 128$ ($sqrt(128) approx 11.3$), scores swing into the tens, causing $e^(s_i)$ on the largest entry to capture nearly 100% of weight and kill gradients elsewhere.]

#outline-box(
  glyph: "R",
  title: "Core Equations: Causal Scaled Dot-Product Attention",
  stroke-color: c-sci-blue,
)[
  At step $t$ (attending only over $1 <= i <= t$), single-head attention computes:
  $ s_i = (q_t dot k_i) / sqrt(d_k), quad w_i = (e^(s_i)) / (sum_(j=1)^t e^(s_j)), quad o_t = sum_(i=1)^t w_i v_i $
  Dividing by $sqrt(d_k)$ restores unit variance when $q_t, k_i$ have independent zero-mean unit-variance entries. All attention weights satisfy $w_i > 0$ and $sum_(i=1)^t w_i = 1$.
]

#sub-heading("2. Convex-Combination Bounds and Mid-Context Dilution")
#p[Look closely at the final weighted sum $o_t = sum_(i=1)^t w_i v_i$. Because exponentials are positive and normalized, every weight satisfies $w_i > 0$ and the weights sum to 1. Just as a student's credit-weighted GPA can never beat their highest grade or fall below their lowest grade, such an average is called a #strong[convex combination].]

#theorem-box(
  "Theorem 2.1: Convex-Combination Boundedness of Attention",
  [Suppose a feature coordinate takes values $x_1, dots, x_L in RR$ across visible positions, with weights $w_i >= 0$ and $sum_(i=1)^L w_i = 1$. Let $m = min_i x_i$ and $M = max_i x_i$. Then output $y = sum_(i=1)^L w_i x_i$ always satisfies:
  $ m <= sum_(i=1)^L w_i x_i <= M $],
  proof: [For each visible position $i in {1, dots, L}$, $m <= x_i <= M$. Since $w_i >= 0$, multiplying preserves inequalities: $w_i m <= w_i x_i <= w_i M$. Summing over $i = 1, dots, L$ gives $m sum_(i=1)^L w_i <= sum_(i=1)^L w_i x_i <= M sum_(i=1)^L w_i$. Substituting $sum_(i=1)^L w_i = 1$ completes the proof.],
)

#side-note(kind: "Cross-Disciplinary")[
  In mechanics, a system's center of mass is also a nonnegative weighted average summing to 1—so the center of mass can never lie outside the convex hull of its particles.
]

#p[Theorem 2.1 reveals the core mechanism behind attention dilution in "lost in the middle" and "context rot" (alongside positional encodings and recency biases that shape the U-shaped recall curve). First, pure attention only blends existing feature values inside their min-max envelope; nonlinear amplification happens later in feed-forward layers. Second, total attention weight is capped at 1. As $L$ grows to 100,000 tokens—or as failed debugging logs pile up—thousands of irrelevant positive terms $e^(s_j)$ flood the denominator $sum_(j=1)^L e^(s_j)$, diluting the share $w_("target")$ left for the needle.]

#p[Practically, trim irrelevant appendices before pasting long documents, place core instructions at the start and end, and start a fresh chat with a concise summary once an old session accumulates a dozen dead-end drafts.]

#example-box(
  "2.1",
  "Hand-Computing Attention Weights and Verifying Convex Bounds",
  [Let $d_k = 4$, raw dot products with 3 keys be $(4, 0, 0)$, and scalar feature values be $(10, 2, -2)$. Compute $w_1, w_2, w_3$ and output $y$ (using $e^2 approx 7.389$), and verify Theorem 2.1.],
  [With $sqrt(d_k) = 2$, scaled scores are $s = (2, 0, 0)$. The denominator is $e^2 + 1 + 1 approx 9.389$, giving $w_1 = 7.389 / 9.389 approx 0.787$ and $w_2 = w_3 = 1 / 9.389 approx 0.1065$. Thus $y = (73.89 + 2 - 2) / 9.389 approx 7.870$, strictly inside $[-2, 10]$.]
)

// ----------------------------------------------------------------------------
// Section 2.2
// ----------------------------------------------------------------------------
#sec-title("Section 2.2", "The Quadratic Wall, KV Cache, and MLA Compression", lbl: <ch2-s2>)

#section-lead(
  [Stretching a prompt from 4,000 to 40,000 tokens does not make the first token arrive 10 times slower—it pushes attention prefill compute up nearly 100-fold. Meanwhile, serving a dozen long chats at once quickly exhausts an 80 GB GPU. Where do these two hardware bills come from?],
  focus: (
    [Quadratic prefill wall],
    [Linear KV-cache memory ledger],
    [GQA & MLA low-rank compression],
  ),
)

#sub-heading("1. The Quadratic Prefill Wall and KV-Cache Memory")
#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 84mm,
  img-path: "../assets/diagrams_en/n_v2_ch02_quad_vs_kv.png",
  fig-id: "2.2",
  caption: "Quadratic prefill scaling vs. linear KV-cache slopes (MHA/GQA/MLA).",
)[
  #p[Every LLM request splits into two distinct phases. Phase 1 is #strong[Prefill]: ingesting all $L$ prompt tokens in parallel and scoring every token $t$ against positions $1, dots, t$. Total pairs equal $1 + 2 + dots + L = L(L + 1) / 2$, so pure attention compute scales as $O(L^2 d)$—the "quadratic wall." Multiplying $L$ by 10 multiplies attention pairs by 100.]
  #p[Phase 2 is #strong[Decode]: generating one output token at a time. At step $t$, the new query $q_t$ only needs past keys $K$ and values $V$—provided the GPU kept them in VRAM instead of recomputing history from scratch. Engines allocate a dedicated memory buffer for these past tensors called the #strong[KV Cache] (Figure 2.2).]
]

#outline-box(
  glyph: "R",
  title: "Core Equations: Attention Compute & KV-Cache Memory",
  stroke-color: c-sci-blue,
  tip: [Dead-end turns in an old chat waste VRAM and dilute weights—open a fresh window after two failed retries. Pinning static instructions at the top hits prefix caching, while repeating key rules at the end avoids mid-context dilution.],
)[
  1. #strong[Prefill Attention Compute:] $C_("attn") = O(L^2 d)$. Increasing $L$ by $10times$ multiplies attention compute by $100times$.
  2. #strong[KV-Cache Memory:] Across $n_("layers")$ layers, $n_("kv")$ stored KV heads per layer, head dimension $d_h$ (written $d_k = d_h$ in §2.1), and $b$ bytes per scalar, one sequence of length $L$ consumes:
  $ M_("KV")(L) = 2 dot b dot n_("layers") dot n_("kv") dot d_h dot L $
]

#sub-heading("2. From GQA Head Sharing to MLA Latent Compression")
#p[Although $M_("KV")(L)$ grows only linearly with $L$, multiplying across tens of thousands of tokens and dozens of concurrent users still produces an intimidating bill. Picture a library assigning every reader a personal scribe who copies an entire 32-volume card index for every single book read—that is standard MHA.]

#p[As Figure 2.3 shows, modern architectures shed that weight in two stages. First came #strong[Grouped-Query Attention] (GQA): since neighboring query heads inspect the same conversation history, groups of 4, 8, or 16 query heads share a single $(K_t, V_t)$ pair, cutting $n_("kv")$ by $4times$ to $16times$ with virtually no loss in quality.]

#p[Second came #strong[Multi-Head Latent Attention] (MLA), using a neat linear-algebra trick. Instead of storing dozens of expanded $K_t, V_t$ vectors in VRAM, MLA projects them down into one skinny "latent vector" $c_t^(K V)$ for storage, then reconstructs what is needed on the fly via matrix associativity when computing attention. In effect, MLA trades a sliver of cheap arithmetic for a $14times$ to $57times$ drop in precious KV memory, multiplying how many long-context chats fit on a single GPU.]

#blend-figure(
  "../assets/diagrams_en/v2_fig02b_kv_cache_mla.png",
  fig-id: "2.3",
  caption: "KV-cache compression across Standard MHA, GQA-8, and DeepSeek MLA.",
  max-h: 96mm,
  max-w: 98%,
)

#renjiao-table(
  columns: (20%, 30%, 20%, 30%),
  headers: ("Architecture", "Stored in KV Cache", "Compression", "Engineering Profile"),
  [MHA (Standard)], [Dedicated $(K_t, V_t)$ per head], [1x (baseline)], [High expressivity; heavy VRAM cost],
  [GQA (Grouped)], [Shared $(K_t, V_t)$ across query groups], [4x to 16x], [Simple; standard in dense open models],
  [MLA (Latent)], [Compact low-rank latent $c_t^(K V)$], [14x to 57x], [Maximizes long-context concurrency],
)

#example-box(
  "2.2",
  "KV-Cache VRAM for a 100,000-Token Context",
  [A 32-layer model uses $d_h = 128$ and FP16 ($b = 2$ bytes) for one $L = 10^5$ sequence ($1"GB" = 10^9$ bytes). (1) Find MHA memory ($n_("kv") = 32$). (2) Find GQA memory ($n_("kv") = 8$). (3) If MLA stores 576 scalars per layer per token instead of 8,192, find its VRAM and compression ratio.],
  [(1) MHA: $2 times 2 times 32 times 32 times 128 times 10^5 approx 52.43$ GB. (2) GQA cuts $n_("kv")$ by 4: $52.43 / 4 approx 13.11$ GB. (3) MLA stores $2 times 32 times 576 times 10^5 approx 3.69$ GB, achieving $8192 / 576 approx 14.22times$ compression.]
)

#science-walk(
  kind: "Science Walk",
  title: "From 512-Token Chunks to Sub-Dollar-per-Million Inference",
)[
  Early Transformers hit the $O(L^2 d)$ wall so fast that documents were sliced into isolated 512-token chunks—leaving pronouns stranded when a name sat in the previous chunk. In 2019, Dai, Yang, and colleagues introduced `Transformer-XL` to pass cached segment states forward like a relay baton.

  Once windows stretched to 100K+ tokens, KV memory became the bottleneck. In May 2024, DeepSeek-V2 introduced Multi-Head Latent Attention (MLA), shrinking KV cache by 93.3% compared to DeepSeek 67B and slashing API pricing to roughly 1–2 RMB (~\$0.14–\$0.28) per million tokens.
]

// ----------------------------------------------------------------------------
// Hands-On Lab 2
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "2", title: "Concurrency Slot Budgeting & Needle-in-a-Haystack Test", lbl: <ch2-lab>)

#lab-sub("Track A: Concurrency Slot Budgeting")
#p[1. Take the 32-layer model from Example 2.2 with 32 GB static weights on an 80 GB GPU.]
#p[2. Compute remaining VRAM available for KV Cache ($80 - 32 = 48$ GB).]
#p[3. Compare MHA (52.43 GB/req) vs. MLA (3.69 GB/req) at $L = 10^5$: how many concurrent chats fit?]

#lab-sub("Track B: Needle-in-a-Haystack Probe")
#p[1. Prepare three copies of an ~8,000-word cohesive essay.]
#p[2. Insert the sentence `"The verification code for this test is BLUE-WHALE-4079."` at 10%, 50%, and 90% depth.]
#p[3. Query each copy in a fresh chat; log retrieval accuracy and time-to-first-token to observe mid-context dilution.]

// ----------------------------------------------------------------------------
// Chapter 2 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 2 Summary", lbl: <ch2-review>, new-page: false)[
  #p[Attention finds clues via convex averages while enforcing two hard bills: quadratic prefill FLOPs and linear KV-cache memory. Trimming noise, prefix caching, and opening fresh chats all follow straight from this ledger.]
  #renjiao-table(
    columns: (22%, 32%, 46%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Convex Bounds], [Attention can amplify signals past any input], [$min x_i <= sum w_i x_i <= max x_i$; extra clutter dilutes target weights],
    [Quadratic Wall], [Doubling text only doubles compute], [Self-attention pairs scale as $O(L^2 d)$ ($10times$ length = $100times$ FLOPs)],
    [KV-Cache Ledger], [Only model weights determine VRAM limits], [$M_("KV") = 2 b n_("layers") n_("kv") d_h L$ dominates long-context concurrency],
    [GQA & MLA], [Saving VRAM requires pruning parameters], [GQA shares heads and MLA compresses latents without shrinking knowledge],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [In single-head scaled dot-product attention, raising a key's score can push output $o_t = sum_(i=1)^t w_i v_i$ outside the min-max range of input value coordinates.])
  #tf-q("2", [Replacing standard MHA with Multi-Head Latent Attention (MLA) sharply reduces the linear KV-cache coefficient per token, expanding concurrent serving capacity.])
  #mc-q("2", [For pure prefill self-attention $O(L^2 d)$, increasing $L$ from 2,000 to 6,000 tokens (fixed $d$) multiplies compute by:], [3x], [6x], [9x], [27x])
  #mc-q("3", [Holding layers, head dim, and precision fixed, using GQA to cut $n_("kv")$ from 32 to 8 scales single-sequence KV cache by:], [$1 slash 16$], [$1 slash 8$], [$1 slash 4$], [$1 slash 2$])

  #practice-sub("Part II: Extended Applications")
  #p[1. (1) An attention head sees scalar values $(-5, 12, 3, 7)$ and reports output $y = 14.2$. Without checking $q$ or $k$, can you prove this is a bug using Theorem 2.1? (2) If length rises from $L_1 = 4,000$ to $L_2 = 20,000$ tokens, by what factor do attention FLOPs and single-stream KV memory grow?]
  #p[2. (1) If code omits dividing by $sqrt(d_k)$ when $d_k = 100$, the Softmax input gap jumps from 2 to 20. Compare $e^(20)$ against $e^2$ to explain gradient vanishing. (2) A 160 GB server holds 80 GB of static weights for a 40-layer GQA model ($n_("kv") = 8, d_h = 128, b = 2$). Serving 16 concurrent chats, what maximum length $L_("max")$ fits?]
  #p[3. Try it yourself: paste a 50-word formatting rule into a chat, follow with 12 rounds of off-topic errors or edits, and test the rule again. Compare against a fresh chat containing only the rule and prompt, explaining the gap via denominator dilution and KV usage.]
]

// ============================================================================
// Chapter 3: Rolling a Weighted Die: Softmax and Temperature
// ============================================================================

#chapter-opener(
  num: "Chapter 3",
  title: "Rolling a Weighted Die: Softmax and Temperature",
  sections: (
    "Softmax Distributions and Temperature Scaling",
    "Nucleus (Top-p) Truncation and Breaking Greedy Loops",
  ),
  intro: [Ask the same model `"Good night"` three times in a row, and the wording shifts every time. Set `temperature = 0`, and it locks onto identical output—yet occasionally gets trapped repeating one phrase forever. Every token comes from rolling a weighted die governed by Softmax and temperature.],
  img-path: "../assets/characters_v3_sketch/GP_disclaimer_dragon.png",
  lbl: <ch3-start>,
)

// ----------------------------------------------------------------------------
// Section 3.1
// ----------------------------------------------------------------------------
#sec-title("Section 3.1", "Softmax Distributions and Temperature Scaling", lbl: <ch3-s1>)

#section-intro-panel(
  scenario: [An API log captures two extremes on the same prompt: at `temperature = 0`, three runs emit byte-identical JSON, though long explanations occasionally stall in a word loop; at `temperature = 1.5`, run 1 crafts a vivid metaphor while run 3 picks a bizarre word and breaks the schema.],
  questions: (
    [How do raw real-valued scores turn into probabilities summing to 1?],
    [What happens to sampling as temperature T approaches 0 or infinity?],
  ),
  focus: (
    [Logits and Softmax],
    [Theorem 3.1: Temperature scaling],
    [High probability $!=$ objective truth],
  ),
)

#p[Why does a chat model vary its phrasing across identical prompts, yet lock down when `temperature` drops to 0? Let us examine the exact formula rolling that next-token weighted die.]

#sub-heading("1. From Logits to Temperature-Scaled Probabilities")
#p[At its final layer, a language model outputs one raw real number $z_i in RR$ for each of the $V$ tokens in its vocabulary, called #strong[logits]. Because logits are arbitrary real numbers (positive or negative), they cannot serve directly as probabilities.]

#p[Softmax solves this using the exponential function $e^(z_i slash T)$, where $T > 0$ is the #strong[temperature]. Exponentials are strictly positive and turn additive score gaps into multiplicative probability ratios. In production code, implementations subtract $z_("max")$ from every $z_i$ first so exponentials never overflow half-precision floats—since both numerator and denominator scale by $e^(-z_("max") slash T)$, the final distribution is identical.]

#outline-box(
  glyph: "R",
  title: "Core Formula: Temperature-Scaled Softmax Distribution",
  stroke-color: c-sci-blue,
)[
  Given vocabulary size $V$, logits $z_1, dots, z_V in RR$, and temperature $T > 0$, the probability of sampling token $i$ is:
  $ P_(i)(T) = (e^(z_i slash T)) / (sum_(j=1)^V e^(z_j slash T)) $
  Subtracting $z_("max")$ from all logits before exponentiating prevents numerical overflow without changing $P_(i)(T)$.
]

#info-card(glyph: "Note", title: "High Probability Does Not Equal Objective Truth")[
  Softmax only measures how plausible a token looks as a statistical continuation of the prompt. A model can assign 98% probability to a fluent token that is factually fabricated.
]

#sub-heading("2. The Temperature Scaling Law and Zero-Temperature Limit")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig03a_softmax_temp.png",
  fig-id: "3.1",
  caption: "Evolution of Softmax probabilities across sampling temperatures T.",
)[
  #p[In Figure 3.1, temperature $T$ acts as a contrast dial on score differences. Dividing logits by $T < 1$ magnifies gaps so the top token dominates; dividing by $T > 1$ compresses gaps so lower-ranked words gain real odds.]
  #p[Theorem 3.1 makes this contrast dial exact for the top two candidates and characterizes both extreme limits.]
]

#theorem-box(
  "Theorem 3.1: Temperature Logit-Gap Scaling and Limiting Regimes",
  [Suppose a finite vocabulary ($V >= 2$) has logits $z_1 >= z_2 >= dots >= z_V$ with top logit gap $Delta z = z_1 - z_2 >= 0$ (strict $Delta z > 0$ when no top tie occurs). For any $T > 0$:
  $ (P_(1)(T)) / (P_(2)(T)) = e^((Delta z) slash T) $
  As $T -> 0^+$, $P_(1)(T) -> 1$ (deterministic greedy decoding, or $1 / m$ across an $m$-way tie); as $T -> infinity$, $P_(i)(T) -> 1 / V$ (uniform sampling over the entire vocabulary).],
  proof: [Dividing $P_(1)(T)$ by $P_(2)(T)$ cancels the shared denominator $sum_(j=1)^V e^(z_j slash T)$, leaving $e^(z_1 slash T) / e^(z_2 slash T) = e^((z_1 - z_2) slash T) = e^((Delta z) slash T)$. Next, divide top and bottom of $P_(1)(T)$ by $e^(z_1 slash T)$ to get $1 / (1 + sum_(k=2)^V e^((z_k - z_1) slash T))$. As $T -> 0^+$, every $z_k < z_1$ drives $(z_k - z_1)/T -> -infinity$, so $e^((z_k - z_1)/T) -> 0$ and $P_(1)(T) -> 1$ (or $1/m$ for an $m$-way tie). As $T -> infinity$, $z_j / T -> 0$, so $e^(z_j slash T) -> 1$ and $P_(i)(T) -> 1 / V$.],
  tip: [Use $T in [0, 0.2]$ for code and strict JSON schemas; use $T in [0.6, 1.0]$ to explore multiple reasoning paths ($T = 0$ produces near-duplicates and prevents reasoning models from branching).],
)

#p[Those two extremes explain both ends of everyday tuning errors. When temperature drops near zero ($T -> 0^+$), the model locks rigidly onto the top-ranked token at every step; if a slightly awkward phrase appears locally, it has zero chance to pick a runner-up synonym and break out of a rut. Conversely, when temperature climbs too high, tens of thousands of rare tail tokens gain non-trivial odds; once one odd word slips into the transcript, subsequent steps build on top of it and drift rapidly into nonsense.]

#p[One subtle hardware quirk often puzzles developers: even at $T = 0$, sending the exact same prompt to an API twice can occasionally yield slightly different phrasing. Why? Floating-point addition across parallel GPU threads is not strictly associative. When server batch sizes shift, tiny rounding differences can flip a near-tie between the top two logits.]

#example-box(
  "3.1",
  "Controlling the Top-Two Odds Ratio via Temperature",
  [Three candidate tokens have logits $z_1 = 4.0, z_2 = 2.0, z_3 = 0.0$ (logit gap $Delta z = 2.0$). Using $e^1 approx 2.718, e^2 approx 7.389, e^4 approx 54.598$, find $P_1 / P_2$ and $P_1$ at $T = 1.0$, $0.5$, and $2.0$.],
  [(1) $T = 1.0$: $P_1 / P_2 = e^2 approx 7.39$, denominator $54.598 + 7.389 + 1 = 62.987$, $P_1 approx 86.7%$. (2) $T = 0.5$: $P_1 / P_2 = e^4 approx 54.60$, $P_1 = e^8 / (e^8 + e^4 + 1) approx 98.2%$. (3) $T = 2.0$: $P_1 / P_2 = e^1 approx 2.72$, $P_1 = e^2 / (e^2 + e^1 + 1) approx 66.5%$.]
)

// ----------------------------------------------------------------------------
// Section 3.2
// ----------------------------------------------------------------------------
#sec-title("Section 3.2", "Nucleus (Top-p) Truncation and Breaking Greedy Loops", lbl: <ch3-s2>)

#section-lead(
  [Cranking temperature up risks derailing into bizarre tail tokens, while setting temperature to zero risks getting stuck repeating one phrase like a scratched record. How do we draw an adaptive cutoff line and break greedy loops?],
  focus: (
    [Fixed Top-k limitations],
    [Adaptive Top-p nucleus truncation],
    [Greedy loops & presence penalty],
  ),
)

#sub-heading("1. From Fixed Top-k to Adaptive Top-p Nucleus Sampling")
#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig03b_topp_nucleus.png",
  fig-id: "3.2",
  caption: "Top-p nucleus sampling dynamically prunes low-probability tail noise.",
)[
  #p[Keeping a fixed #strong[Top-$k$] list of candidates fails at both extremes. On a near-certain prompt (`"The capital of France is"`), 2 tokens hold 99% of probability, so $k = 40$ lets 38 nonsense words into the lottery. On creative story prompts, dozens of valid verbs compete, so $k = 40$ cuts off good choices.]
  #p[#strong[Top-$p$ nucleus sampling] adapts dynamically to each step's sharpness (Figure 3.2). Like capturing 90% of daily rainfall—2 hours during a cloudburst vs. 12 hours during a drizzle—it retains just enough top tokens to reach cumulative probability $p$ and zeroes out the noisy tail.]
]

#outline-box(
  glyph: "R",
  title: "Core Rule: Top-p Nucleus Truncation & Renormalization",
  stroke-color: c-sci-blue,
)[
  Sort token probabilities descending as $P_((1)) >= P_((2)) >= dots >= P_((V))$. Given threshold $p in (0, 1]$, keep the smallest top-$m$ prefix whose cumulative mass reaches $p$:
  $ m = min { k in {1, dots, V} : sum_(i=1)^k P_((i)) >= p } $
  Retain only nucleus tokens $cal(V)_p = {w_((1)), dots, w_((m))}$ (for $P_((1)), dots, P_((m))$), zero out all remaining probabilities, and renormalize kept probabilities by dividing by $S_m = sum_(i=1)^m P_((i))$ before sampling.
]

#p[When paired with temperature, Top-$p$ provides double protection: temperature $T$ first reshapes the contrast among plausible candidates, and Top-$p$ then slices off the long tail outside cumulative mass $p$ before renormalizing the core set $cal(V)_p$ to sum to 1. Even if you raise $T$ slightly to encourage creative phrasing, wild outlier words stay locked outside the lottery.]

#science-walk(
  kind: "Science Walk",
  title: "Why the Andes Unicorn Kept Repeating a University Name",
)[
  Does always picking the highest-probability token guarantee good prose? At ICLR 2020, Ari Holtzman and colleagues tested a news prompt about finding unicorns in the Andes using greedy decoding and beam search (beam width $32$).

  At first the story flowed smoothly. Once a professor from the National Autonomous University of Mexico (`UNAM`) entered the text, however, beam search locked into endlessly repeating UNAM titles and departments until it hit the token limit—a breakdown called text degeneration that sparked Top-$p$ sampling.
]

#sub-heading("2. Greedy Repetition Loops and Presence Penalty")
#half-split(
  side: "right",
  fig-width: 64mm,
  max-h: 76mm,
  img-path: "../assets/diagrams_en/n_v2_ch03_repetition_penalty.png",
  fig-id: "3.3",
  caption: "Zero-temperature greedy loop vs. breaking the cycle with presence penalty.",
)[
  #p[Why does greedy decoding ($T = 0$) trap models in loops? Self-attention matches current queries against exact keys already sitting in the recent context, creating an echo that boosts recently emitted tokens. Under $T = 0$, the model never picks the runner-up, locking into a self-reinforcing $A -> B -> A$ cycle.]
  #p[API engines break this cycle with a #strong[presence penalty] $alpha_("pen") > 0$: any token that has appeared at least once in the prior context has $alpha_("pen")$ subtracted from its logit $z_i$ before Softmax (Figure 3.3), allowing fresh synonyms to overtake stale words.]
]

#example-box(
  "3.2",
  "Top-k vs. Top-p Truncation and Renormalization",
  [Descending candidate probabilities are `(apple: 0.45, banana: 0.25, pear: 0.15, orange: 0.08, melon: 0.04, wrench: 0.03)`. (1) Under Top-$k = 2$, what is the renormalized probability of `apple`? (2) Under Top-$p = 0.80$, how many tokens survive, and what are the new probabilities of `apple` and `pear`?],
  [(1) Top-$k = 2$ keeps `apple` and `banana` ($S_2 = 0.70$), giving `apple` $0.45 / 0.70 approx 64.3%$. (2) Cumulative sums: $0.45 < 0.80$, $0.70 < 0.80$, $0.85 >= 0.80$, so $m = 3$. Renormalizing by $0.85$ gives `apple` $0.45 / 0.85 approx 52.9%$ and `pear` $0.15 / 0.85 approx 17.6%$.]
)

// ----------------------------------------------------------------------------
// Hands-On Lab 3
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "3", title: "Card-Draw Temperature Die & Diversity Probe", lbl: <ch3-lab>)

#lab-sub("Track A: Paper-and-Pencil Sampling")
#p[1. Prepare 100 numbered slips split roughly $98 : 2$ (modeling $T = 0.5$) and $67 : 24 : 9$ (modeling $T = 2.0$).]
#p[2. Draw 10 times with replacement from each pool, recording which candidate token appears on every draw.]
#p[3. Count how many distinct tokens were sampled in each group to see how higher temperature flattens tail odds.]

#lab-sub("Track B: Temperature Sweep Probe")
#p[1. Fix the prompt: `"Complete in one sentence: Suddenly, the lab oscilloscope flashed blue and..."`]
#p[2. Generate 4 completions each at $T = 0.0$, $0.7$, and $1.6$ (or Precise / Balanced / Creative presets if sliders are unavailable).]
#p[3. Tally how many distinct sentence patterns emerge at each setting and note where off-topic drift or grammar breaks appear.]

// ----------------------------------------------------------------------------
// Chapter 3 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 3 Summary", lbl: <ch3-review>, new-page: false)[
  #p[Temperature and Top-$p$ govern output stability and diversity, while factual accuracy depends on model weights and verification—never on temperature alone.]
  #renjiao-table(
    columns: (20%, 32%, 48%),
    inset-y: 4.0pt,
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Softmax Prob.], [98% probability means 98% likely true], [Measures statistical fluency, not factual verification],
    [Temp. Scaling], [Temperature merely tweaks writing flair], [Scales odds ratio exponentially as $e^((Delta z) slash T)$; $T -> 0^+$ is greedy],
    [Top-$p$ Nucleus], [Keeping more candidates makes AI smarter], [Dynamically cuts noisy tails once cumulative mass hits $p$],
    [Presence Penalty], [$T = 0$ prevents every kind of error], [Greedy decoding invites $A -> B -> A$ loops; penalties break ties],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [If Softmax outputs a 0.98 probability for the next token, the statement being generated has a 98% chance of being objectively true.])
  #tf-q("2", [Lowering temperature $T$ increases the top-two odds ratio $P_1 / P_2 = e^((Delta z) slash T)$, while $T -> infinity$ drives the distribution toward uniform $1 / V$.])
  #mc-q("2", [When the top logit gap is $Delta z = z_1 - z_2 = 1.2$, what temperature $T$ sets $P_1 / P_2 = e^2$?], [0.4], [0.6], [1.2], [2.4])
  #mc-q("3", [Given descending probabilities $(0.40, 0.30, 0.16, 0.09, 0.05)$, how many tokens does Top-$p = 0.85$ retain?], [2], [3], [4], [5])

  #practice-sub("Part II: Extended Applications")
  #p[1. Prove #strong[shift invariance] of Softmax: adding any constant $c in RR$ to every logit ($z_i' = z_i + c$) leaves $P_i'(T) = P_(i)(T)$ unchanged.]
  #p[2. (1) Given logit gap $Delta z = 1.5$, find $T$ such that $P_1 / P_2 = e^(0.5) approx 1.65$. (2) For probabilities $(0.55, 0.25, 0.12, 0.05, 0.03)$ with Top-$p = 0.85$, find $m$ and the renormalized probability of the second token.]
  #p[3. Try it yourself: ask a niche historical-year question three times at $T = 0$. If it gives the exact same wrong year three times, explain the difference between sampling randomness and parametric knowledge error, and explain why raising $T$ will not fix wrong facts.]
]

// ============================================================================
// Chapter 4: Is Bigger Always Better? Scaling Laws, Roofline Limits, and MoE
// ============================================================================

#chapter-opener(
  num: "Chapter 4",
  title: "Is Bigger Always Better? Scaling Laws, Roofline Limits, and MoE",
  sections: (
    "Power-Law Scaling and Streaming Latency Bottlenecks",
    "MoE Memory-Compute Decoupling & Edge-Cloud Sizing",
  ),
  intro: [DeepSeek's flagship weights total 671B parameters—yet it activates only 37B per token, generating text faster in the cloud than dense 70B models while still refusing to fit on a single 80 GB GPU. Three quantitative ledgers explain why: scaling power laws, the GPU Roofline, and sparse MoE decoupling.],
  img-path: "../assets/characters_v3_sketch/QW_guofeng_teen.png",
  lbl: <ch4-start>,
)

// ----------------------------------------------------------------------------
// Section 4.1
// ----------------------------------------------------------------------------
#sec-title("Section 4.1", "Power-Law Scaling and Streaming Latency Bottlenecks", lbl: <ch4-s1>)

#section-intro-panel(
  scenario: [Training logs show that scaling a dense model from 7B to 70B with matching data multiplies total compute by roughly 100x, yet cuts reducible validation error by only about a fifth. Meanwhile, during inference on an 80 GB card, the first token arrives in under half a second while subsequent tokens trickle out noticeably slower.],
  questions: (
    [Why does halving reducible error demand exponential growth in parameters?],
    [Which hardware wall limits prefill vs. token-by-token decoding?],
  ),
  focus: (
    [Theorem 4.1: Power-law scaling],
    [GPU Roofline compute vs. bandwidth],
    [Two-phase streaming latency],
  ),
)

#p[Why did early labs scale dense models into hundreds of billions of parameters—and why did hardware speed stall as models grew larger? Let us trace the compute math first during pretraining, then on the GPU chip during serving.]

#sub-heading("1. Chinchilla Scaling Laws and Diminishing Returns")
#p[Early LLM training often built oversized models starved for training data. In 2022, Hoffmann et al. corrected this imbalance: given the exact same total compute budget, a 70B #emph[Chinchilla] model trained on 1.4 trillion tokens decisively beat a 280B #emph[Gopher] model trained on only 300 billion tokens. That study established the compute-optimal scaling rule linking parameter count $N$ and training tokens $D$: $D approx 20 N$ (with total pretraining compute $C approx 6 N D$). Modern edge models go even further, paying extra one-time training cost to feed far more than $20 N$ tokens so inference stays compact and fast.]

#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig04a_chinchilla_law.png",
  fig-id: "4.1",
  caption: "Log-log Chinchilla scaling frontier and irreducible entropy floor.",
)[
  #p[Under compute-optimal scaling, cross-entropy loss separates into two pieces: $L(N) = L_0 + E(N)$. Here $L_0$ is the irreducible entropy floor of natural language—even an omniscient predictor cannot guess which synonym an author happens to prefer next—while $E(N) = A dot N^(-alpha)$ is the #strong[excess (reducible) loss] above $L_0$. Under Chinchilla compute-optimal scaling ($D approx 20 N$, Hoffmann et al., 2022), the effective frontier exponent typically sits in $alpha in (0.05, 0.15)$—distinct from Kaplan et al.'s (2020) parameter-only total-loss exponent ($alpha_N approx 0.076$) and Chinchilla's additive parameter-term exponent ($alpha approx 0.34$) (Figure 4.1).]
  #p[Theorem 4.1 answers the natural follow-up question for compute budgets: when you scale both parameters and training data by a factor $k$, by what exact fraction does reducible error shrink?]
]

#theorem-box(
  "Theorem 4.1: Power-Law Scaling Reduction",
  [Under compute-optimal scaling $D approx 20 N$ in its valid regime, if excess (reducible) loss follows $E(N) = A dot N^(-alpha)$ ($A > 0$, $alpha > 0$; typically $alpha in (0.05, 0.15)$ empirically), scaling parameters by $k > 1$ reduces excess loss by a constant factor:
  $ E(k N) = k^(-alpha) E(N) $
  Cutting excess loss in half requires scaling parameters by $k_(1 slash 2) = 2^(1 / alpha)$.],
  proof: [Substitute $k N$ into the power law: $E(k N) = A(k N)^(-alpha) = A k^(-alpha) N^(-alpha) = k^(-alpha) E(N)$. Setting $k^(-alpha) E(N) = (1/2) E(N)$ gives $k^(-alpha) = 2^(-1)$, and raising both sides to $-1/alpha$ yields $k_(1 slash 2) = 2^(1 / alpha)$.],
)

#p[Plug real numbers into $k = 2^(1 / alpha)$ and the incentive to stop brute-force dense scaling becomes obvious. At $alpha = 0.10$, halving reducible error demands $2^(10) = 1024times$ more parameters—and with $D approx 20 N$ keeping data in step, total training FLOPs $C approx 6 N D$ explode by more than a millionfold. Straight as the line looks on a log-log plot (Figure 4.1), in real hardware budgets it represents a steep wall of diminishing returns that forced the field toward sparse MoE models and test-time reasoning.]

#sub-heading("2. GPU Roofline and Two-Phase Streaming Latency")
#p[Once a model is trained, serving speed depends on where the chip sits on its #strong[Roofline plot] (Figure 4.2). The key metric is #strong[arithmetic intensity $I$]: how many floating-point operations the GPU executes per byte fetched from VRAM. Think of a chef stir-frying: haul in one full crate of vegetables and chop for an hour straight, and your speed is limited by knife skill (compute); sprint back to the walk-in fridge for a single scallion before every cut, and almost all your time goes to walking (memory bandwidth).]

#p[Streaming an LLM reply splits cleanly across those two sides of the Roofline. In #strong[Prefill], the GPU ingests all $L_("in")$ input tokens at once as large matrix multiplications—each weight fetched from VRAM serves hundreds of tokens simultaneously, so arithmetic intensity $I$ is high and execution hits the flat #strong[compute ceiling], making Time to First Token ($t_("TTFT")$) governed by peak TFLOPS and $O(L_("in")^2 d)$.]

#p[In #strong[Decode], everything flips. For a single stream (`batch = 1`), emitting just 1 output token still forces the GPU to stream all active weights $M_("active")$ and the growing KV cache $M_("KV")(L)$ across memory buses. Arithmetic intensity $I$ drops into the bandwidth-bound regime (around $2 / b$ FLOP/byte for weight streaming), sliding down onto the sloped #strong[memory-bandwidth wall] where compute cores sit mostly idle waiting on VRAM—locking Time Per Output Token ($t_("TPOT")$) behind bandwidth $B_("mem")$.]

#blend-figure(
  "../assets/diagrams_en/v2_fig04b_gpu_roofline.png",
  fig-id: "4.2",
  caption: "GPU Roofline model contrasting compute-bound prefill vs. bandwidth-bound decode.",
  max-h: 96mm,
  max-w: 98%,
)

#outline-box(
  glyph: "R",
  title: "Core Equations: Two-Phase Streaming Latency",
  stroke-color: c-sci-blue,
)[
  For prompt length $L_("in")$ and $N_("out") >= 1$ generated tokens, total response time is:
  $ T(L_("in"), N_("out")) = t_("TTFT")(L_("in")) + (N_("out") - 1) dot t_("TPOT") $
  - #strong[Prefill ($t_("TTFT")$, compute-bound):] Limited by peak TFLOPS and $O(L_("in")^2 d)$.
  - #strong[Decode ($t_("TPOT")$, bandwidth-bound):] Single-stream (`batch = 1`) must stream active weights $M_("active")$ and KV cache $M_("KV")(L)$ per token, bounded below by $t_("TPOT") >= (M_("active") + M_("KV")(L)) / B_("mem")$ (in short contexts where $M_("KV")(L) lt.double M_("active")$, the cache term is negligible).
]

#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 82mm,
  framed: true,
  img-path: "../assets/real_photos_toned/real_gpu_hbm3e_wafer.jpg",
  fig-id: "4.3",
  caption: "CoWoS silicon interposer bonding HBM3/HBM3e stacks next to the compute die.",
)[
  #p[Translating those two bottlenecks into practice explains both server batching and personal prompting habits. Cloud servers combine requests from many users into batches so one weight read generates dozens of tokens at once, pushing arithmetic intensity back onto the compute ceiling.]
  #p[Because memory bandwidth $B_("mem")$ throttles single-stream generation so tightly, modern AI accelerators bond high-bandwidth HBM3/HBM3e stacks onto a CoWoS silicon interposer millimeters from the compute die (Figure 4.3).]
]

#info-card(glyph: "Tip", title: "Mathematical Corollary: The \"Wide-In, Concise-Out\" Speedup")[
  At moderate lengths, reading prompts rides the fast compute ceiling while generating verbose answers crawls along the bandwidth slope. Give the model rich reference context upfront, then ask for `"a 3-line summary or minimal code diff"` to cut slow $N_("out")$ steps—though at extreme prompt lengths, $O(L^2 d)$ slows prefill too, so strip irrelevant files first.
]

#example-box(
  "4.1",
  "Power-Law Reduction and Streaming Latency Breakdown",
  [(1) With $alpha = 0.10$ and $10^(-0.1) approx 0.794$, by what factor does reducible error change from 7B to 70B? How much scaling halves error? (2) If $t_("TTFT") = 0.8$ s and $t_("TPOT") = 0.025$ s/token, how long does outputting 201 tokens take?],
  [(1) $E(70"B") / E(7"B") = 10^(-0.1) approx 0.794$; halving requires $k = 2^(10) = 1024times$. (2) After the first token, 200 more follow: $T = 0.8 + 200 times 0.025 = 5.8$ s.]
)

#science-walk(
  kind: "Science Walk",
  title: "Why Viral Reasoning Models Say \"Server Busy\"",
  img-path: "../assets/characters_v3_sketch/DS_server_busy.png",
)[
  When breakout reasoning models launched in early 2025, users frequently hit `"Server busy, please try again later."` Two physical laws explain the bottleneck.

  First is queueing latency: with service rate $mu$ and arrival rate $lambda < mu$, wait times grow roughly as $1 / (mu - lambda)$, spiking vertically as traffic approaches capacity. Second is KV-cache exhaustion: long chains of thought hold HBM slots several times longer per request, forcing gateways to shed load before the cluster crashes.
]

// ----------------------------------------------------------------------------
// Section 4.2
// ----------------------------------------------------------------------------
#sec-title("Section 4.2", "MoE Memory-Compute Decoupling & Edge-Cloud Sizing", lbl: <ch4-s2>)

#section-lead(
  [Why can a 671B-parameter MoE model with 37B active parameters stream faster in the cloud than a dense 70B model, yet refuse to fit on an 80 GB workstation GPU? Separating total memory from per-step compute reveals the exact sizing rules.],
  focus: (
    [MoE memory-compute decoupling],
    [Short-context decode speed ceiling],
    [Edge vs. cloud sizing],
  ),
)

#sub-heading("1. Decoupling Static VRAM from Active Compute")
#figure-aside(
  side: "right",
  fig-width: 44mm,
  img-path: "../assets/characters_v3_sketch/DS_not_fat_teen.png",
  fig-id: "4.4",
  caption: "DeepSeek (\"not fat—only 37B active!\"): 671B total weights sit in VRAM; only 37B fire per token.",
  max-h: 48mm,
)[
  #p[In a dense model, every parameter participates in every token, tying capacity directly to speed ($P_("active") = P_("total")$). #strong[Mixture of Experts] (MoE) splits bulky feed-forward blocks into dozens of smaller "experts" guarded by a lightweight router. For each token, the router wakes only the top matching experts while leaving the rest idle in VRAM (Figure 4.4).]
]

#outline-box(
  glyph: "R",
  title: "Core Equations: MoE Decoupling & Short-Context Speed Bound",
  stroke-color: c-sci-blue,
)[
  Given total parameters $P_("total")$, active parameters per step $P_("active")$, bytes per parameter $b$, and memory bandwidth $B_("mem")$, in the short-context single-stream regime ($M_("KV")(L) lt.double M_("active")$, #box[`batch = 1`]):
  $ M_("weights") = b dot P_("total"), quad M_("active") = b dot P_("active"), quad C_("step") approx 2 P_("active"), quad v_("max") approx B_("mem") / M_("active") $
  Hardware fit depends on $P_("total")$ (all experts must reside in VRAM), whereas FLOPs per token ($approx 74$ GFLOP for 671B/37B, roughly half of dense 70B) and short-context speed depend on $P_("active")$ (at long contexts or high concurrency, $M_("KV")(L)$ must be included in bandwidth cost).
]

#p[Every term in those four equations maps to an exact hardware reality. Static weight VRAM $M_("weights")$ multiplies by $P_("total")$ because the router could summon any expert on the very next token, so every expert must sit resident in fast VRAM. Yet per-step compute $C_("step") approx 2 P_("active")$ (one multiply plus one add per active parameter) and short-context single-stream speed $v_("max")$ depend strictly on $P_("active")$: the memory bus only streams the 37B active slice per token, running nearly twice as fast as a dense 70B model.]

#sub-heading("2. Sizing Models Across Edge and Cloud Tiers")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 92mm,
  img-path: "../assets/diagrams_en/n_v2_ch04_edge_cloud_tiers.png",
  fig-id: "4.5",
  caption: "Estimated INT4 VRAM footprint (~0.6 GB per 1B total parameters, incl. ~20% overhead) vs. hardware tiers.",
)[
  #p[Never size static weights right up to 100% of GPU VRAM: spilling even a sliver onto host RAM over the PCIe bus drops decode speed below 1 token/s, and dynamic KV cache plus intermediate activations also need headroom.]
  #p[Consequently, laptops and single-GPU workstations fit 0.5B–32B dense models (or compact MoEs like 30B-A3B), while 600B+ flagship MoEs belong on multi-GPU cloud clusters that pool hundreds of gigabytes of VRAM and amortize hardware across hundreds of concurrent users (Figure 4.5).]
]

#side-note(kind: "Think")[
  Quantizing a model from FP16 ($b = 2$) down to INT4 ($b = 0.5$) multiplies its short-context single-stream speed ceiling $v_("max")$ by what factor?
]

#example-box(
  "4.2",
  "Single 80 GB GPU Fit and Decode Speed Comparison",
  [On an 80 GB GPU with $B_("mem") = 960$ GB/s, evaluate three 4-bit ($b = 0.5$) models: (1) dense 72B/72B, (2) mid-sized MoE 120B/12B, and (3) flagship MoE 671B/37B. Which fit on one card, and what are their short-context $v_("max")$ ceilings?],
  [Static weights: (1) $36$ GB (fits), (2) $60$ GB (fits), (3) $335.5$ GB (exceeds 80 GB, so no single-card decode speed applies). Speeds: dense 72B streams all 36 GB per token, $v_("max") approx 960 / 36 approx 26.7$ tokens/s; 120B/12B streams only 6 GB, $v_("max") approx 960 / 6 = 160$ tokens/s.]
)

// ----------------------------------------------------------------------------
// Hands-On Lab 4
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "4", title: "GPU VRAM Budgeting & Streaming Speed Audit", lbl: <ch4-lab>)

#lab-sub("Track A: VRAM & Compute Sandbox")
#p[1. Reserve at least 8 GB of GPU VRAM for KV Cache and runtime overhead.]
#p[2. Using 8-bit quantization ($b = 1$ byte), fill in fit status and $C_("step")$ below:]

#renjiao-table(
  columns: (28%, 18%, 18%, 18%, 18%),
  headers: ("Hardware Tier", "Qwen 7B Dense", "Qwen 32B Dense", "MoE 80B/8B", "MoE 671B/37B"),
  [Total / Active Params], [7B / 7B], [32B / 32B], [80B / 8B], [671B / 37B],
  [Per-Step Compute $C_("step")$], [—], [—], [—], [—],
  [Tier A: 1x 24 GB GPU], [—], [—], [—], [—],
  [Tier B: 2x 48 GB GPUs], [—], [—], [—], [—],
  [Tier C: 8x 80 GB GPUs], [—], [—], [—], [—],
)
#p[3. Under 4-bit quantization ($b = 0.5$) on Tier C (640 GB), how much VRAM remains for KV Cache on 671B?]

#lab-sub("Track B: Inferring Streaming Speed")
#p[1. Send one chat model the same prompt twice, asking first for a 40-word summary, then a 250-word expansion.]
#p[2. Time $t_("TTFT")$ (request sent to first token) and total duration $T$ (to final token) with a stopwatch.]
#p[3. Estimate output token counts and apply Example 4.1's latency formula to back-calculate decode speed in tokens/s.]

// ----------------------------------------------------------------------------
// Chapter 4 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 4 Summary", lbl: <ch4-review>, new-page: false)[
  #p[Scaling yields diminishing returns, single-stream decode hits memory bandwidth rather than peak compute, and MoE decouples total capacity from per-step cost.]
  #renjiao-table(
    columns: (20%, 36%, 44%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Power-Law Scaling], [Doubling parameters halves error], [$E(k N) = k^(-alpha) E(N)$; halving requires $2^(1 / alpha)$ scaling],
    [Two-Phase Roofline], [High TFLOPS guarantees fast streaming], [Prefill is compute-bound; single-stream decode is bandwidth-bound],
    [MoE Decoupling], [671B/37B only needs VRAM for 37B], [$P_("total")$ governs VRAM fit; $P_("active")$ governs FLOPs and speed],
    [VRAM Headroom], [16 GB weights fit cleanly in 16 GB VRAM], [Must leave room for dynamic KV Cache and runtime activations],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications", new-page: true)[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [If a model's excess loss exponent is $alpha = 0.10$, doubling its compute-optimal parameters cuts excess loss in half.])
  #tf-q("2", [During streaming generation, time-to-first-token $t_("TTFT")$ is governed primarily by compute throughput, while single-stream $t_("TPOT")$ is bounded below by memory bandwidth.])
  #mc-q("2", [An MoE model with 120B total and 15B active parameters loaded in 8-bit ($b = 1$ byte) has static weights $M_("weights")$ and per-step compute $C_("step")$ around:], [15 GB, 30 GFLOP], [120 GB, 30 GFLOP], [120 GB, 240 GFLOP], [240 GB, 30 GFLOP])
  #mc-q("3", [With $t_("TTFT") = 0.5$ s and $t_("TPOT") = 0.02$ s/token, streaming 151 output tokens takes:], [3.00 s], [3.50 s], [3.52 s], [4.02 s])

  #practice-sub("Part II: Extended Applications")
  #p[1. A model family has scaling exponent $alpha = 0.20$. (1) Scaling from 10B to 320B ($32 = 2^5$) reduces $E(N)$ by what factor? (2) To halve error again, by what factor must parameters grow?]
  #p[2. (1) Holding a prompt fixed, generating 101 tokens takes 2.4 s and 301 tokens takes 6.4 s. Find $t_("TPOT")$ (plus tokens/s) and $t_("TTFT")$. (2) Compare FP16 ($b = 2$) dense 70B vs. 240B/20B MoE on $M_("weights")$ and $C_("step")$.]
  #p[3. A student loads 4-bit weights of a 32B model (filling 16 GB exactly) onto a 16 GB GPU, and it crashes with OOM as soon as a long prompt runs. Which two runtime memory consumers were forgotten, and how should sizing change?]
]
