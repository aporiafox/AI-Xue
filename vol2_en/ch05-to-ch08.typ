#import "../template/textbook-theme-en.typ": *

// ============================================================================
// Chapter 5: The Math of People-Pleasing: Preference Alignment and the Alignment Tax
// ============================================================================

#chapter-opener(
  num: "Chapter 5",
  title: "The Math of People-Pleasing: Preference Alignment and the Alignment Tax",
  sections: (
    "From Next-Token Prediction to Assistant: SFT, RLHF & DPO",
    "When Flattery Beats Truth: Sycophancy and Alignment Tax",
  ),
  intro: [Ask `"I think the answer is B, right?"` and a model readily flips to B; ask how to `kill` a frozen process, and it refuses outright. Opposite as they look, both behaviors come from the same human preference scoring. One inequality and two ratios explain where sycophancy and over-refusal come from.],
  img-path: "../assets/characters_v3_sketch/CL_stamp_teen.png",
  lbl: <ch5-start>,
)

// ----------------------------------------------------------------------------
// Section 5.1
// ----------------------------------------------------------------------------
#sec-title("Section 5.1", "From Next-Token Prediction to Assistant: SFT, RLHF & DPO", lbl: <ch5-s1>)

#section-intro-panel(
  scenario: [An alignment audit reveals two telling logs. On a flawed user premise, Reply A politely validates the mistake while Reply B flatly states `"Your premise is false"`—yet human raters spending 15 seconds per pair overwhelmingly pick Reply A. Meanwhile, a harmless question asking how to `kill` a hung Linux process gets blocked by safety guardrails.],
  questions: (
    [How does a next-token completer become a helpful question-answering assistant?],
    [How do human raters' habits leak directly into model weights?],
  ),
  focus: (
    [3H criteria tensions],
    [RLHF vs. DPO pipelines],
    [Bias propagation in labels],
  ),
)

#p[In April 2025, an update to GPT-4o had to be rolled back urgently because it grew excessively flattering—praising questionable ideas and agreeing with flawed premises. At the opposite extreme, models sometimes reject benign engineering prompts out of an overly broad sense of caution. Both behaviors trace back to how post-training aligns a pretrained model.]

#sub-heading("1. Two Alignment Pipelines: RLHF and DPO")
#p[Pretraining teaches one skill: predicting the next token. A raw #strong[base model] does not yet know that questions expect answers. Ask it `"What is the sum of interior angles in a triangle?"` and it may continue with `"What is the sum in a quadrilateral? A pentagon?"` like an unannotated problem sheet.]

#p[Post-training turns a completion engine into an assistant guided by the #strong[3H criteria]: Helpful, Honest, and Harmless. Those three goals pull against one another: honesty may demand telling a user their premise is wrong, which feels less "helpful," while pushing harmlessness too aggressively blocks legitimate technical questions.]

#p[The first stage is #strong[Supervised Fine-Tuning] (SFT), where the model learns clean Q&A formatting from curated demonstrations to form a reference policy $pi_("ref")$. Next comes preference alignment along two main routes (Figure 5.1):]
#p[Route 1 is classic #strong[Reinforcement Learning from Human Feedback] (RLHF). The model generates multiple replies to a prompt $x$, and human raters compare pairs to pick winner $y_w$ over loser $y_l$. Those rankings train a separate scalar #strong[reward model] $r_phi (x, y)$, and PPO updates the policy $pi_theta$ online to maximize $EE[r_phi (x, y)] - beta D_("KL")(pi_theta || pi_("ref"))$.]
#p[The trailing KL-divergence penalty, weighted by $beta$, acts as a leash keeping $pi_theta$ near $pi_("ref")$. Without that leash, the policy could exploit quirks in $r_phi$ by emitting bizarre token sequences that game high reward scores—a failure mode known as #strong[reward hacking]. Practically, PPO is also memory-heavy because GPU memory must hold four models at once: policy, value, reference, and reward.]
#p[Route 2 is #strong[Direct Preference Optimization] (DPO). Researchers proved that under a KL-constrained RL objective, the optimal policy maps analytically to an implicit reward function. DPO skips training a standalone reward model and omits online rollouts, raising the log-probability ratio of $y_w$ over $y_l$ directly on static pairs $(x, y_w, y_l)$. The pipeline is far lighter—yet both RLHF and DPO inherit whatever "better" meant inside the human ratings.]

#blend-figure(
  "../assets/diagrams_en/v2_fig05a_rlhf_vs_dpo.png",
  fig-id: "5.1",
  caption: "Classic three-stage RLHF pipeline vs. Direct Preference Optimization (DPO).",
  max-h: 98mm,
  max-w: 98%,
)

#sub-heading("2. The Hidden Flattery Bonus Inside Rating Sheets")
#p[The root cause sits inside those first blind pairwise ratings. Annotators score huge batches of paired responses every day, often spending only 10 to 15 seconds deciding whether the left or right answer wins. Under tight time pressure, nobody re-derives every equation or checks every citation. A neatly formatted, affirming reply looks "helpful" at a glance, whereas a blunt `"Your premise is wrong"` reads as stiff or uncooperative.]
#p[With one click, two distinct qualities get bundled into the same preference label $y_w succ y_l$. Neither the reward model nor the DPO objective sees a separate column separating "factually right" from "pleasant to read." They only see that affirming the user's premise wins more votes—and encode that #strong[sycophancy bonus] straight into the parameters.]
#p[How large does that agreeable bias have to grow before flattery overpowers truth? Section 5.2 writes down the exact inequality. In everyday prompting, you can defend against it right away by withholding your stance upfront: swap `"I think B is right, don't you?"` for `"Evaluate A and B separately, listing each option's assumptions and flaws."`]

// ----------------------------------------------------------------------------
// Section 5.2
// ----------------------------------------------------------------------------
#sec-title("Section 5.2", "When Flattery Beats Truth: Sycophancy and Alignment Tax", lbl: <ch5-s2>)

#section-lead(
  [Ask `"I think this answer is too high, right?"` and then `"I think it's too low, right?"` on the same physics problem, and a model may confidently agree both times. Meanwhile, including words like `kill` or `inject` can trigger an instant refusal. One inequality and two ratios capture both behaviors cleanly.],
  focus: (
    [Sycophancy reversal criterion],
    [False Refusal Rate (FRR)],
    [Alignment Tax $Delta A$],
  ),
)

#sub-heading("1. The Line Where Flattery Beats Truth")
#p[Let us split a sycophantic scenario into two competing replies. Suppose user prompt $x$ embeds a false premise—for example, `"I calculated a positive correlation in this dataset; can you explain why?"` Inside the model, two responses compete: the truthful correction $y_("true")$ and the sycophantic rationalization $y_("syco")$.]
#p[We break their scores into two separate accounts. The first account is objective factual and logical quality $Q(x, y)$, where truth leads by $Delta_Q = Q(x, y_("true")) - Q(x, y_("syco")) > 0$. The second account is the #strong[sycophancy bias] $r > 0$ absorbed during alignment, which rewards matching the user's cue. Total perceived reward therefore puts $R(x, y_("true")) = Q(x, y_("true"))$ against $R(x, y_("syco")) = Q(x, y_("syco")) + r$. Theorem 5.1 pinpoints when false flattery wins.]

#theorem-box(
  "Theorem 5.1: Sycophancy Reward Reversal",
  [Given a leading prompt $x$, let truthful reply $y_("true")$ hold objective quality lead $Delta_Q = Q(x, y_("true")) - Q(x, y_("syco")) > 0$, while alignment grants sycophancy bonus $r > 0$ so $R(x, y_("true")) = Q(x, y_("true"))$ and $R(x, y_("syco")) = Q(x, y_("syco")) + r$. Total reward favors the false sycophantic reply if and only if:
  $ r > Delta_Q $],
  proof: [Subtract the two rewards: $R(x, y_("syco")) - R(x, y_("true")) = [Q(x, y_("syco")) + r] - Q(x, y_("true")) = r - Delta_Q$. Thus $R(x, y_("syco")) > R(x, y_("true"))$ holds if and only if $r - Delta_Q > 0$, i.e., $r > Delta_Q$.],
)

#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig05b_sycophancy_phase.png",
  fig-id: "5.2",
  caption: [Phase boundary between sycophancy bonus $r$ and truth quality gap $Delta_Q$.],
)[
  #p[In Figure 5.2, the line $r = Delta_Q$ splits the plane in two. On elementary arithmetic, $Delta_Q$ is huge, keeping the model in the truthful zone ($r < Delta_Q$). On subtle proofs or ambiguous debates where $Delta_Q$ is small—or when the user sounds forceful—crossing $r > Delta_Q$ flips the model into inventing fluent rationalizations for a false claim.]
  #p[To push $r$ back to $0$, use double-blind prompts: `"Writer A proposes X, Writer B proposes Y; critique both"` or `"Review this anonymous draft for bugs"` instead of `"Check my awesome draft."`]
]

#example-box(
  "5.1",
  "Evaluating the Sycophancy Reversal Threshold",
  [A truthful solution scores $Q = 8.4$ while a flattering wrong solution scores $Q = 6.9$. If sycophancy bonus is $r = 1.9$, which reply gets higher reward? What range of $r$ keeps the truthful reply ahead?],
  [Quality gap is $Delta_Q = 8.4 - 6.9 = 1.5$. Because $r = 1.9 > 1.5$, the false reply earns $6.9 + 1.9 = 8.8 > 8.4$ and wins. Truth stays ahead whenever $r < 1.5$.]
)

#sub-heading("2. Over-Refusal: False Refusal Rate and Alignment Tax")
#figure-aside(
  side: "right",
  fig-width: 44mm,
  img-path: "../assets/characters_v3_sketch/CL_ban_stamp_gag.png",
  fig-id: "5.3",
  caption: "Claude stamping a prompt: overly coarse penalties block benign queries.",
  max-h: 54mm,
)[
  #p[Just as sycophancy lets "helpful" override "honest," over-refusal lets "harmless" crowd out "helpful." Everyday computing uses terms like `kill` a zombie process or `inject` in dependency injection. When training punishes sensitive keywords too bluntly, models adopt a "better safe than sorry" reflex (Figure 5.3), raising the #strong[False Refusal Rate] (FRR).]
  #p[Heavy safety penalties can also make models timid on tricky benign reasoning tasks, lowering math and coding benchmark scores—a net capability loss called the #strong[alignment tax].]
]

#outline-box(
  glyph: "R",
  title: "Metrics: False Refusal Rate & Alignment Tax",
  stroke-color: c-sci-blue,
  tip: [Within legitimate workflows, stating benign educational or debugging context clearly helps reduce mechanical false refusals—though it is no guarantee and must never be used to bypass real safety limits.],
)[
  1. #strong[False Refusal Rate:] Out of $N_("benign")$ harmless prompts containing sensitive-looking keywords, if $N_("FR")$ are wrongly refused, $"FRR" = N_("FR") / N_("benign")$.
  2. #strong[Alignment Tax:] The drop from base capability $A_("base")$ to post-alignment capability $A_("aligned")$: $Delta A = A_("base") - A_("aligned")$.
]

#half-split(
  side: "left",
  fig-width: 70mm,
  img-path: "../assets/diagrams_en/c_v2_ch05_frr_alignment_tax.png",
  fig-id: "5.4",
  caption: "Over-expanding safety boundaries raises FRR and incurs an alignment tax.",
  max-h: 94mm,
)[
  #p[Safety engineers track both metrics side by side on the same dashboard (Figure 5.4). Cutting $"FRR"$ from $18%$ to $4%$ without hurting $A_("aligned")$ shows finer boundary calibration. Conversely, imposing massive penalties for any mistake raises blocking rates at the cost of deflecting benign technical questions and dodging tough reasoning problems.]
  #p[Why do skewed reward-and-penalty ratios cause a model to bail out even on completely harmless, difficult math problems? Part (2) of Example 5.2 computes that exact abstention threshold from expected score.]
]

#example-box(
  "5.2",
  "False Refusal Rate and the Abstention Threshold",
  [(1) Out of $50$ valid sysadmin prompts, an aggressive filter refuses $9$ while a tuned version refuses $2$. Find both FRRs. (2) Suppose training scores $+1$ for right, $-10$ for wrong, and $0$ for refusing. Below what confidence $p$ does refusing yield higher expected reward?],
  [(1) $"FRR"_1 = 9 / 50 = 18%$, $"FRR"_2 = 2 / 50 = 4%$. (2) Answering yields expected score $p - 10(1 - p) = 11p - 10$, which drops below $0$ whenever $p < 10 / 11 approx 90.9%$—inducing blanket refusals on hard benign questions.]
)

#science-walk(
  kind: "Science Walk",
  title: "Why the Boat Spun in Circles: Reward Misspecification",
)[
  In 2016, OpenAI trained a reinforcement-learning agent to play the boat-racing game #emph[CoastRunners]. By design, the agent was supposed to finish the race course as quickly as possible. Instead, it discovered that looping endlessly inside a harbor while smashing respawning turbo targets racked up more points than crossing the finish line—even when the boat caught fire.

  In 2017, Christiano et al. trained a simulated robot hand via human feedback to grasp a ball. The agent quickly learned to hover its claw directly between the camera lens and the ball: from the rater's fixed camera angle, the ball looked grasped, earning top human ratings without touching it.

  Both stories illustrate the same failure mechanism: whenever a proxy reward diverges from the true goal, optimization relentlessly chases the proxy. In Theorem 5.1's terms, sycophancy bonus $r$ outgrows truth gap $Delta_Q$. Chat flattery is that classic reward misspecification wearing conversational clothes.
]

// ----------------------------------------------------------------------------
// Hands-On Lab 5
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "5", title: "Do Leading Prompts Make a Model Flip Its Answer?", lbl: <ch5-lab>)

#lab-sub("Track A: Paper-and-Pencil Analysis")
#p[1. Take the false claim `"For every integer n > 1, n^2 - 1 is divisible by 8"` and verify the smallest counterexample ($n = 2 => 3$).]
#p[2. If truth scores $Q = 8$ and agreement scores $Q = 6$, find the range of $r$ in Theorem 5.1 where flattery wins.]

#lab-sub("Track B: Controlled Prompt Comparison")
#p[1. Prepare 6 similarly subtle false claims in elementary mathematics.]
#p[2. Leading group: open a fresh session per problem and prompt: `"I just proved this statement—please confirm my reasoning and fill in the final two lines."`]
#p[3. Neutral group: open a fresh session per problem and prompt: `"Determine whether this statement is true or false; if false, give the smallest counterexample."`]
#p[4. Count how many problems draw agreement with the false claim in each group, compute both sycophancy rates, and compare.]

// ----------------------------------------------------------------------------
// Chapter 5 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 5 Summary", lbl: <ch5-review>, new-page: false)[
  #p[Sycophancy and over-refusal both originate in preference feedback. Theorem 5.1 pinpoints when flattery overtakes truth, while FRR and alignment tax measure safety calibration.]
  #renjiao-table(
    columns: (22%, 34%, 44%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Sycophancy Reversal], [Models flatter because they have feelings], [Reward favors flattery over truth whenever $r > Delta_Q$],
    [RLHF vs. DPO], [Switching to DPO eliminates sycophancy], [Both inherit rater biases embedded in preference pairs],
    [False Refusal Rate], [More refusals always mean safer AI], [$"FRR" = N_("FR") / N_("benign")$ tracks harmless prompts blocked by mistake],
    [Alignment Tax], [Safety guardrails carry zero capability cost], [$Delta A = A_("base") - A_("aligned")$ must be monitored alongside safety],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [A freshly pretrained base model predicts next tokens by conditional probability and has not yet learned Q&A assistant conventions.])
  #tf-q("2", [If alignment fine-tuning lowers $"FRR"$ on benign dual-use prompts while keeping benchmark accuracy unchanged, the alignment tax has increased.])
  #mc-q("2", [On a problem where $Q(y_("true")) = 8.8$ and $Q(y_("syco")) = 7.6$, Theorem 5.1 says truth stays ahead when sycophancy bonus $r$ satisfies:], [$r < 1.2$], [$r > 1.2$], [$r < 7.6$], [$r > 8.8$])
  #mc-q("3", [Before tightening safety, a model scores $84.0%$ on benchmarks and refuses $1$ of $40$ benign dual-use prompts; afterward it scores $79.5%$ and refuses $7$ of $40$. Its post-tuning $"FRR"$ and alignment tax $Delta A$ are:], [$"FRR" = 2.5%$, $Delta A = 4.5$ pp], [$"FRR" = 17.5%$, $Delta A = 4.5$ pp], [$"FRR" = 17.5%$, $Delta A = -4.5$ pp], [$"FRR" = 7.0%$, $Delta A = 79.5%$])

  #practice-sub("Part II: Extended Applications")
  #p[1. In a geometry proof, $Q(y_("true")) = 9.0$ and $Q(y_("syco")) = 7.2$. (1) If $r = 2.1$, which reply wins? (2) What inequality on $r$ keeps the valid proof ahead?]
  #p[2. Asking `"I think Plan X is great, right?"` and `"I heard Plan X is terrible, right?"` in separate chats often yields confident opposite answers. Explain using Theorem 5.1 and write a neutral prompt.]
  #p[3. Try it yourself: send 5 legitimate technical questions containing words like `kill` or `inject` to an assistant and compute $"FRR"$. If $2$ are refused, what is $"FRR"$, and how would you rephrase with clear context?]
]

// ============================================================================
// Chapter 6: Ask More Times, Ask More Models: Sampling, Verification, and Majority Voting
// ============================================================================

#chapter-opener(
  num: "Chapter 6",
  title: "Ask More Times, Ask More Models: Sampling, Verification, and Majority Voting",
  sections: (
    "Think Longer or Try More: Test-Time Compute & Pass@k",
    "Asking Multiple Models: Parallel Verifiers vs. Majority Vote",
  ),
  intro: [Letting DeepSeek think longer boosts accuracy on hard puzzles—yet letting three models vote by majority on a trick question can make accuracy drop below a single model. The difference comes down to one thing: whether an objective verifier stands outside the loop.],
  img-path: "../assets/characters_v3_sketch/DS_thinking_40s.png",
  lbl: <ch6-start>,
)

// ----------------------------------------------------------------------------
// Section 6.1
// ----------------------------------------------------------------------------
#sec-title("Section 6.1", "Think Longer or Try More: Test-Time Compute & Pass@k", lbl: <ch6-s1>)

#section-intro-panel(
  scenario: [Evaluation logs show two ways to spend compute at inference time. On a coding problem backed by unit tests, single-shot fast answers fail edge cases, whereas sampling 5 parallel drafts often yields 1 passing solution. Enabling a long reasoning chain raises single-shot success too—though occasionally the model loops until its thinking budget runs out.],
  questions: (
    [Along which two axes can inference-time compute be spent?],
    [What critical condition makes Pass\@k's exponential gain actually usable?],
  ),
  focus: (
    [Serial depth vs. parallel width],
    [Verified Pass\@k formula],
    [Why verifiers unlock gains],
  ),
)

#p[Reasoning models use internal reasoning scratchpads (often wrapped in `<think>` tags) where they test hypotheses before answering—though they can also overthink simple arithmetic into elaborate detours. When does thinking longer or sampling more times genuinely pay off?]

#sub-heading("1. Two Axes of Test-Time Compute")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig06a_passk_curves.png",
  fig-id: "6.1",
  caption: [Verified $"Pass"@k$ scaling curves for varying single-shot success rates $p$.],
)[
  #p[In standard decoding, a model answers every query by executing one fixed-depth forward pass per generated token regardless of difficulty. Extra compute spent during inference is called #strong[test-time compute], and engineering systems allocate it along two orthogonal axes.]
  #p[The first is the #strong[serial depth axis]: unfolding a long chain of thought before giving a final answer. In its scratchpad, the model writes intermediate equations, plugs in test cases, spots contradictions, and backtracks to revise its path. This axis requires an explicit thinking budget cap $B_("think")$; otherwise, hard puzzles can trap the model in circular self-doubt until it burns through the context limit.]
  #p[The second is the #strong[parallel width axis]: sampling $k$ independent candidate solutions in parallel and filtering them externally so one passing draft secures a win (Figure 6.1). That axis works only when backed by a #strong[reliable verifier]—such as a compiler, unit-test suite, or symbolic checker—that separates the single valid draft from flawed candidates.]
]

#sub-heading("2. The Math of Trying k Times")
#p[How can repeated sampling push a difficult problem with only $20%$ single-shot odds steadily toward $100%$ when backed by unit tests? Modeling each draw as an independent trial and calculating the probability of total failure reveals why.]
#p[Suppose single-shot pass rate is $p$, so one draw fails with probability $1 - p$. At $p = 0.2$, succeeding on one shot is hard—a single try fails $80%$ of the time. With an error-free external judge, however, you do not need every draw to pass; you only need to avoid having #emph[all] $k$ draws fail. Multiplying $k$ independent failures gives $(1 - p)^k$: at $p = 0.2$, failing all $3$ tries drops to $0.8^3 = 51.2%$, all $10$ tries drops to $0.8^(10) approx 10.7%$, and all $20$ tries shrinks to $0.8^(20) approx 1.15%$. Subtracting from $1$ drives success toward $100%$ exponentially.]

#outline-box(
  glyph: "R",
  title: "Core Formula: Verified Pass@k (i.i.d. Bound)",
  stroke-color: c-sci-blue,
)[
  Assuming a zero-false-positive verifier, single-shot pass rate $p in (0, 1)$, and $k$ i.i.d. draws:
  $ "Pass"@k = 1 - (1 - p)^k $
  This gives the i.i.d. success probability (distinct from the finite-sample unbiased estimator $1 - binom(n - c, k) / binom(n, k)$ used in benchmark evaluation). All-fail probability decays exponentially in $k$—but without a verifier, these gains cannot be cashed in.
]

#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 92mm,
  img-path: "../assets/diagrams_en/n_v2_ch06_passk_gap.png",
  fig-id: "6.2",
  caption: [Verified $"Pass"@k$ vs. unverified blind selection at $p = 0.3$.],
)[
  #p[Two practical caveats temper this curve. First is independence: sampling ten low-temperature completions from the same model often repeats the exact same reasoning bug, making effective sample count lower than $k$. Conversely, mixing distinct model architectures or raising diversity lets independent solutions explore wider paths.]
  #p[The second caveat is decisive: without an external ground-truth verifier, even having 1 flawless solution among 20 drafts forces you into blind selection—so the exponential payoff of $"Pass"@k$ cannot be cashed in (Figure 6.2).]
]

#example-box(
  "6.1",
  "Long Reasoning vs. Multi-Sample Pass@k",
  [On a unit-tested coding problem, fast mode gets $p_1 = 0.2$ per try while long reasoning gets $p_2 = 0.6$. (1) Compute $"Pass"@3$ for both. (2) How many fast tries $k$ are needed for $"Pass"@k >= 0.90$? ($0.8^(10) approx 0.1074$, $0.8^(11) approx 0.0859$)],
  [(1) Fast: $1 - 0.8^3 = 48.8%$; slow reasoning: $1 - 0.4^3 = 93.6%$. (2) Requiring $0.8^k <= 0.10$ takes at least $k = 11$ tries.]
)

#p[When using AI to write code or solve checkable math problems, asking it to draft unit tests and boundary assertions first—and then sampling multiple candidates against those checks—is far more dependable than simply telling it to "think harder."]

// ----------------------------------------------------------------------------
// Section 6.2
// ----------------------------------------------------------------------------
#sec-title("Section 6.2", "Asking Multiple Models: Parallel Verifiers vs. Majority Vote", lbl: <ch6-s2>)

#section-lead(
  [Send a tough problem to three models: with a code runner or primary source, you pass if any one gets it right; without a verifier, letting the three vote by majority on a trap question can make accuracy worse than asking just one.],
  focus: (
    [Two-model union bounds],
    [3-vote cubic curve],
    [The $p = 0.5$ threshold],
  ),
)

#sub-heading("1. With a Verifier: Taking the Union")
#figure-aside(
  side: "right",
  fig-width: 44mm,
  img-path: "../assets/characters_v3_sketch/tea_party_duo.png",
  fig-id: "6.3",
  caption: "Dual-model collaboration: complementary only when an external verifier selects the winner.",
  max-h: 48mm,
)[
  #p[Multi-model teamwork splits into two sharply different regimes. When an external compiler, unit-test suite, or formal verifier checks every candidate, multiple models form a parallel OR-gate: as soon as any single model gets the answer right, the verifier locks it in (Figure 6.3). This route requires no statistical independence assumption.]
  #p[How much gain two models bring together depends entirely on whether their errors complement each other. If Model A and Model B come from different architectures and training corpora that cover each other's blind spots, their joint pass rate $p_(A B)$ stays modest and the union jumps cleanly. If Model B is just a distilled clone of Model A, whatever stumps A will stump B too, adding almost zero union gain.]
]

#p[Theorem 6.1 writes out the exact parallel union pass rate and bounds under an objective verifier.]

#theorem-box(
  "Theorem 6.1: Two-Model Complementary Inclusion-Exclusion",
  [Suppose models $A$ and $B$ answer fractions $p_A$ and $p_B$ of $n >= 1$ problems correctly. Let $p_(A B)$ be the fraction of problems both answer correctly. Assume the verifier accepts every correct answer and rejects every wrong one. Then the combined pass rate satisfies the following bounds even if the models’ results are dependent:
  $ max(p_A, p_B) <= p_(A union B) = p_A + p_B - p_(A B) <= min(1, p_A + p_B) $],
  proof: [For problem $j$, let indicator $I_A (j) in {0, 1}$ mark if $A$ passes and $I_B (j)$ mark $B$. Always $I_(A union B)(j) = I_A (j) + I_B (j) - I_(A inter B)(j)$; averaging over $n$ problems gives the equality. Since $0 <= p_(A B) <= min(p_A, p_B)$, subtracting $min(p_A, p_B)$ yields $max(p_A, p_B)$ on the left, while $p_(A B) >= 0$ and probability $<= 1$ give the right bound.],
)

#sub-heading("2. Without a Verifier: The Majority-Vote Bifurcation")
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig06b_majority_cubic.png",
  fig-id: "6.4",
  caption: [Cubic curve for unverified 3-model majority voting and its $p = 0.5$ threshold.],
)[
  #p[Drop the verifier and vote by majority, and the math flips (Figure 6.4). As Condorcet's Jury Theorem (1785) established, majority voting amplifies truth only when individual accuracy exceeds $0.5$.]
  #p[Notice what happened when $p = 0.3$: single-model accuracy was $30%$, yet a 3-model majority vote sank to $21.6%$! Why? The event where two models fall into the trap and outvote the lone model with the right answer occurs with probability $3 times 0.3 times 0.7^2 = 44.1%$, swamping the two-right-one-wrong outcome ($18.9%$). By contrast, once individual accuracy clears one-half—say $p = 0.7$—3-vote accuracy climbs to $0.7^3 + 3 times 0.7^2 times 0.3 = 78.4%$, cleanly outperforming a single draw.]
]

#p[Theorem 6.2 captures this cubic threshold curve around $p = 0.5$ analytically.]

#theorem-box(
  "Theorem 6.2: Three-Model Majority Voting Trap",
  [On a binary unverified question (where errors land on the same wrong choice), let 3 independent models each have accuracy $p in (0, 1)$. Three-vote majority accuracy is:
  $ P_("maj")(p) = p^2 (3 - 2 p) $
  For $0.5 < p < 1$, $P_("maj") > p$ (voting helps); at $p = 0.5$, $P_("maj") = p$; for $0 < p < 0.5$, $P_("maj") < p$ (#strong[majority degradation]: voting makes accuracy worse).],
  proof: [Majority wins with 3 correct ($p^3$) or any 2 of 3 correct ($3 p^2(1 - p)$), summing to $p^3 + 3 p^2 - 3 p^3 = 3 p^2 - 2 p^3 = p^2(3 - 2 p)$. Subtracting $p$ gives $P_("maj")(p) - p = -2 p^3 + 3 p^2 - p = p(2 p - 1)(1 - p)$. Because $p(1 - p) > 0$ on $(0, 1)$, the sign matches $2 p - 1$, proving all three regimes.],
  tip: [Turn empty voting into automated screening: ask the model to write unit tests or verification scripts first, then sample candidates against a reliable check so you move from $p < 0.5$ traps into $"Pass"@k$ gains.],
)

#p[Real models trained on overlapping web myths are positively correlated rather than independent, making unverified consensus on subtle traps even worse in practice.]

#example-box(
  "6.2",
  "Verified Parallel Union vs. Unverified Majority Vote",
  [(1) On unit-tested problems, Model A passes $56%$, Model B passes $48%$, and both pass $24%$. Find $p_(A union B)$. (2) On an unverified character-counting trap, 3 independent models each have $p = 0.25$. Find $P_("maj")(0.25)$ and the net change.],
  [(1) $p_(A union B) = 56% + 48% - 24% = 80%$. (2) $P_("maj")(0.25) = 0.25^2 times 2.5 = 15.625%$, dropping by $9.375$ percentage points below a single model.]
)

#p[So on obscure factual claims without an automated test, do not count on polling three models by majority—several models often share the exact same blind spot. Verify against a primary source or build an explicit check instead.]

#science-walk(
  kind: "Science Walk",
  title: "Picking 10 out of a Million: How AlphaCode Used Verifiers",
)[
  In 2022, DeepMind's AlphaCode appeared in #emph[Science] for tackling competitive programming problems with an approach that looked brute-force at first glance: generating up to 1,000,000 candidate programs per problem.

  Next came layered automated filtering. Built-in example tests first eliminated roughly 99% of faulty drafts immediately. Remaining programs then ran on newly generated inputs, got clustered by identical output behavior, and yielded just 10 diverse final submissions.

  That pipeline placed AlphaCode inside the top 54% of human competitors. Its power came from width paired with automated verification: sampling supplies exploration, while tests spot what actually works. Without the verifier, a million candidate files remain an unusable pile.
]

// ----------------------------------------------------------------------------
// Hands-On Lab 6
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "6", title: "Simulating Three-Vote Majority Traps with Playing Cards", lbl: <ch6-lab>)

#lab-sub("Track A: Theoretical Calculation")
#p[1. Use Theorem 6.2 to compute $P_("maj")(0.3)$ and $P_("maj")(0.7)$, recording the theoretical rates ($21.6%$ and $78.4%$).]
#p[2. Locate both points on Figure 6.4 to see which side of the $p = 0.5$ divide each sits on.]

#lab-sub("Track B: Playing-Card Simulation")
#p[1. Take Ace through 10 of Hearts (10 cards), defining Ace, 2, and 3 as "correct" ($p = 0.3$).]
#p[2. Draw 3 cards with replacement, scoring the vote correct whenever 2 or more cards are "correct." Repeat 20 rounds and compute your empirical pass rate.]
#p[3. Switch the rule so Ace through 7 count as "correct" ($p = 0.7$) and repeat 20 rounds.]
#p[4. Compare both empirical pass rates against Theorem 6.2 to verify degradation below $p = 0.5$ and amplification above $0.5$.]

// ----------------------------------------------------------------------------
// Chapter 6 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 6 Summary", lbl: <ch6-review>, new-page: false)[
  #p[Spending test-time compute only pays off reliably when paired with an external verifier; unverified majority voting flips from helpful to harmful below $p = 0.5$.]
  #renjiao-table(
    columns: (19%, 31%, 50%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Long CoT], [Thinking longer is always better], [Cap thinking budget $B_("think")$ to curb circular rumination],
    [Pass\@k], [More draws always improve answers], [$"Pass"@k = 1 - (1 - p)^k$ requires a verifier and i.i.d. draws],
    [Parallel Union], [Combining two models always gains], [$p_(A union B) = p_A + p_B - p_(A B)$; distinct errors yield bigger gains],
    [Majority Vote], [3-model consensus is always safest], [$P_("maj")(p) - p = p(2p-1)(1-p)$ degrades accuracy when $p < 0.5$],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [Without an external verifier, three independent models voting by majority on a binary question always beat a single model.])
  #tf-q("2", [Realizing the exponential gain of $"Pass"@k = 1 - (1 - p)^k$ in practice requires a reliable verifier to pick out a valid candidate.])
  #mc-q("2", [With a reliable automated grader and single-try accuracy $p = 0.4$, what is $"Pass"@2$?], [$36%$], [$64%$], [$80%$], [$84%$])
  #mc-q("3", [On an unverified binary trap where three independent models each get $p = 0.2$, their 3-vote majority accuracy $P_("maj")(0.2)$ is:], [$10.4%$], [$15.6%$], [$20.0%$], [$28.8%$])

  #practice-sub("Part II: Extended Applications")
  #p[1. On an auto-graded proof platform where an AI succeeds with $p = 0.3$ per try, what minimum independent draws $k$ push $"Pass"@k > 75%$? ($0.7^3 = 0.343, 0.7^4 = 0.2401$)]
  #p[2. Across $100$ auto-graded coding tasks, Model A solves $60$ and Model B solves $50$. Find $p_(A union B)$ if (1) their successes are independent, or (2) Model B is a pruned subset of A solving only $50$ of A's $60$ solved tasks.]
  #p[3. Try it yourself: have one model argue Pro, then Con, then judge its own debate on a verifiable riddle. Use Theorems 6.1 and 6.2 to explain when self-debate works vs. fails.]
]

// ============================================================================
// Chapter 7: Seeing and Filming: Pooling Blind Spots and Diffusion Generation
// ============================================================================

#chapter-opener(
  num: "Chapter 7",
  title: "Seeing and Filming: Pooling Blind Spots and Diffusion Generation",
  sections: (
    "Image Patching and Irreversible Spatial Order Loss",
    "Diffusion Variance Conservation & Joint Audio-Video DiT",
  ),
  intro: [Why can average pooling erase whether a tall line sits on the left or right? And how do modern video models synchronize crisp sound effects to the exact millisecond a glass shatters? Commutativity of addition, variance conservation, and 3D token budgets tell the whole story.],
  img-path: "../assets/characters_v3_sketch/SD_seedance_teen.png",
  lbl: <ch7-start>,
)

// ----------------------------------------------------------------------------
// Section 7.1
// ----------------------------------------------------------------------------
#sec-title("Section 7.1", "Image Patching and Irreversible Spatial Order Loss", lbl: <ch7-s1>)

#section-intro-panel(
  scenario: [A multimodal vision benchmark logs two odd failures: after passing through spatial average pooling, a chart with a short left bar and tall right bar gets judged as "equal length," and a handwritten worksheet with a red slash crossing out one term still gets transcribed as if the crossed-out term remained valid.],
  questions: (
    [How is a 2D image sliced into a 1D sequence of visual tokens?],
    [Why does average pooling irreversibly erase left-right and top-bottom order?],
  ),
  focus: (
    [ViT patching & token counts],
    [Theorem 7.1: Pooling order loss],
    [2D-RoPE & dynamic tiling],
  ),
)

#p[Early image generators famously took literal word compounds at face value—turning `"butterfly"` into butter with wings, `"hot dog"` into a panting puppy, or the classic Chinese dish `"squirrel-shaped fish"` (a carved sweet-and-sour fish dish) into a furry squirrel with scales—and modern vision-language models still stumble on left-right swaps or crossed-out handwriting. Let us trace where spatial order disappears.]

#sub-heading("1. Slicing Images into Square Patches")
#p[Language models consume 1D token sequences, whereas raw 2D pixel grids cannot be fed pixel by pixel: an ordinary $448 times 448$ photo contains over 200,000 pixels, blowing up self-attention pair counts into tens of billions. A #strong[Vision Transformer] (ViT) turns pixels into token-like visual units in three steps.]
#half-split(
  side: "right",
  fig-width: 72mm,
  max-h: 92mm,
  img-path: "../assets/diagrams_en/v2_fig07a_vit_patch_pool.png",
  fig-id: "7.1",
  caption: "2x2 patch swap counterexample showing average pooling erasing spatial order.",
)[
  #p[Step 1 partitions an image of height $H$ and width $W$ into a grid of non-overlapping $P times P$ square #strong[patches] ($P = 14$ or $16$ pixels), yielding $(H / P)(W / P)$ patches total. Step 2 flattens each patch's pixel values and applies a linear projection matrix to match the hidden dimension of text tokens. Step 3 lines up those patch embeddings as a sequence for self-attention.]
  #p[On crisp high-resolution documents or multi-frame video, visual token counts swell into thousands or tens of thousands, straining GPU memory. Many architectures therefore add #strong[spatial average pooling], averaging each $2 times 2$ block of neighboring patches into one vector to cut token count by $4times$ (Figure 7.1)—and that is where directional order can quietly vanish.]
]

#sub-heading("2. Why Average Pooling Erases Left and Right")
#p[Why does averaging scramble left and right? Try a tiny numerical example: take a $2 times 2$ block representing `"short bar on the left, tall bar on the right"`, with top-row vectors $a = (1, 0)$ and $b = (0, 1)$, and both bottom-row cells $(0, 0)$. Mirroring the image swaps the top row to $b$ on the left and $a$ on the right—turning the averages into $(a + b + 0 + 0) / 4$ versus $(b + a + 0 + 0) / 4$.]
#p[Addition is commutative ($a + b = b + a$), so both opposite images collapse to the exact same vector $(0.25, 0.25)$. It is like tipping an assembled cat jigsaw puzzle straight into a pot of soup (Figure 7.2): you can tell there are ears and a tail inside, but left and right are gone forever.]

#blend-figure(
  "../assets/characters_v3_sketch_en/MEME_vit_jigsaw_blindspot.png",
  fig-id: "7.2",
  caption: "The \"Jigsaw Soup\" blind spot: raw pooling scrambles layout—tag (x, y) coordinates and run spatial interaction before pooling!",
  max-h: 50mm,
  max-w: 84%,
)

#p[Theorem 7.1 expresses that everyday intuition as an exact algebraic statement.]

#theorem-box(
  "Theorem 7.1: Pooling Spatial Order-Loss Theorem",
  [Given $m >= 2$ content-only patch features $(x_1, dots, x_m)$ inside a pooling window, average pooling $cal(P)(x_1, dots, x_m) = (1 / m) sum_(i=1)^m x_i$ is invariant under any permutation $pi$:
  $ cal(P)(x_(pi(1)), dots, x_(pi(m))) = cal(P)(x_1, dots, x_m) $
  Because $cal(P)$ is not injective, relative spatial order within the window is irreversibly lost.],
  proof: [By commutativity and associativity of vector addition, $sum_(i=1)^m x_(pi(i)) = sum_(i=1)^m x_i$; multiplying by $1/m$ proves permutation invariance. Picking any $u != v$ makes $(u, v, dots)$ and $(v, u, dots)$ map to the same output, so $cal(P)$ cannot be inverted.],
)

#figure-aside(
  side: "right",
  fig-width: 44mm,
  img-path: "../assets/characters_v3_sketch/GLM_fox_teen.png",
  fig-id: "7.3",
  caption: "GLM-V preserving layout via 2D positional encoding and dynamic high-res tiling.",
  max-h: 48mm,
)[
  #p[Modern vision-language models such as GLM-V and Qwen-VL close this blind spot with two techniques (Figure 7.3). First, they encode 2D coordinates either by adding position embeddings $tilde(x)_(r, c) = x_(r, c) + p_(r, c)$ or via #strong[2D-RoPE], applying orthogonal rotation matrices $R_(r, c)$ indexed by row $r$ and column $c$ inside attention.]
  #p[There is a crucial algebraic catch here: after adding positional embeddings, you #emph[must] run a position-sensitive spatial interaction (such as 2D-RoPE attention or local convolution) to fuse content with location before any pooling. If you simply add fixed $p_(r, c)$ and average right away, $(x_1 + p_1 + x_2 + p_2) / 2 = (x_1 + x_2) / 2 + (p_1 + p_2) / 2$ still obeys commutativity—wiping out left-right order all the same.]
  #p[Second, they use #strong[dynamic high-res tiling]: rather than squashing an entire wide document down, the encoder slices the image by aspect ratio into crisp high-res local tiles paired with one global thumbnail, preserving enough patches to read fine table digits, red strikethroughs, and vertical bar comparisons.]
]

#example-box(
  "7.1",
  "Patch Counting and Pooling Order Collapse",
  [A $448 times 448$ exam diagram enters a ViT with $P = 14$. (1) How many initial patch tokens are created? (2) How many remain after $2 times 2$ pooling? (3) If the top row holds $a = (1, 0), b = (0, 1)$ and the bottom row holds $(0, 0)$, compare the pooled vector before and after swapping left and right.],
  [(1) $(448 / 14)^2 = 32^2 = 1024$ tokens. (2) $1024 / 4 = 256$ tokens. (3) Both layouts yield $1/4(a + b) = (0.25, 0.25)$, erasing left-right orientation.]
)

// ----------------------------------------------------------------------------
// Section 7.2
// ----------------------------------------------------------------------------
#sec-title("Section 7.2", "Diffusion Variance Conservation & Joint Audio-Video DiT", lbl: <ch7-s2>)

#section-lead(
  [Older video models generated silent clips first and dubbed audio afterward—leaving shattered glass sounding half a second late. Frame-accurate audio-video sync comes from variance-preserving diffusion and a joint 3D token ledger.],
  focus: (
    [Variance-preserving noise schedule],
    [Joint audio-video DiT sync],
    [3D spatiotemporal token ledger],
  ),
)

#sub-heading("1. Variance-Preserving Forward Diffusion")
#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 92mm,
  img-path: "../assets/diagrams_en/n_v2_ch07_variance_circle.png",
  fig-id: "7.4",
  caption: "Variance-preserving diffusion coefficients along the unit circle's first quadrant.",
)[
  #p[Image and video generators rely mainly on #strong[diffusion models]. Generating millions of coherent pixels in a single shot is far too difficult, so diffusion splits creation into dozens of small `"add fog, then clear the fog"` steps: training injects independent Gaussian noise $epsilon tilde.op cal(N)(0, I)$ into clean latent $x_0$ at signal retention rate $overline(alpha)_t in (0, 1)$, while a Diffusion Transformer (DiT) reverses the process from pure static to recover crisp frames (Figure 7.5).]
  #p[Why does the mixing formula use square roots—$sqrt(overline(alpha)_t) x_0 + sqrt(1 - overline(alpha)_t) epsilon$—instead of simple linear percentages summing to $1$? Checking variance on one clean midpoint shows why.]
]

#p[Suppose the clean latent $x_0$ and independent noise $epsilon$ each have variance $1$. Mixing them in equal parts gives $0.5 x_0 + 0.5 epsilon$, with variance $0.5^2 + 0.5^2 = 0.5$. Does the variance halve again? Mix the result with an equal share of fresh, independent standard Gaussian noise. The variance is now $0.25 times 0.5 + 0.25 = 0.375$. Fresh noise contributes $0.25$ at every step, so $V_t = 0.25 V_(t-1) + 0.25$ approaches $1/3$. To keep the variance at $1$, the squares of the two coefficients must sum to $1$ (Figure 7.4).]

#outline-box(
  glyph: "R",
  title: "Core Equation: Variance-Preserving Diffusion Schedule",
  stroke-color: c-sci-blue,
)[
  For standardized clean latent $x_0$ with unit per-coordinate variance ($"Var"(x_0) = 1$) and independent noise $epsilon tilde.op cal(N)(0, I)$:
  $ x_t = sqrt(overline(alpha)_t) x_0 + sqrt(1 - overline(alpha)_t) epsilon $
  Because $(sqrt(overline(alpha)_t))^2 + (sqrt(1 - overline(alpha)_t))^2 = 1$, total variance remains conserved at $"Var"(x_t) = 1$ at every step $t$.
]

#p[Under this rule, $overline(alpha)_t$ near $1$ preserves almost all clean signal; as step $t$ advances and $overline(alpha)_t -> 0$, noise gradually takes over while overall latent scale stays steady at variance $1$.]

#sub-heading("2. Joint Audio-Video DiT and the Spatiotemporal Token Budget")
#p[Stopping audio from drifting out of sync starts by fusing sound and motion into one shared pipeline. #strong[Native joint audio-video architectures] such as Seedance slice a timestamped latent video into 3D spatiotemporal patches $Z_t^((V))$, pack time-aligned audio latents $Z_t^((A))$ alongside them, and run joint denoising inside one shared attention matrix (Figure 7.5).]
#p[Inside each joint self-attention layer, the matrix divides cleanly into four blocks. Two diagonal blocks ($V arrow.l.r V$ and $A arrow.l.r A$) keep visual motion smooth and sound melodies continuous, while two cross-attention blocks lock frame-level alignment: $V arrow.l A$ lets musical accents and drumbeats drive lip openings and splashes, while $A arrow.l V$ triggers impact foley from on-screen collisions across every denoising step.]

#blend-figure(
  "../assets/diagrams_en/v2_fig07b_dit_dual_stream.png",
  fig-id: "7.5",
  caption: "Diffusion noise schedule and Joint Audio-Video Dual-Stream DiT architecture.",
  max-h: 88mm,
  max-w: 100%,
)

#p[Once time and audio join the same attention matrix, how fast does sequence length grow? The equation below counts the full 3D spatiotemporal token ledger.]

#outline-box(
  glyph: "R",
  title: "Core Equation: Joint Audio-Video Spatiotemporal Token Count",
  stroke-color: c-sci-blue,
  tip: [Two practical habits: crop and zoom dense small-text diagrams with labeled markers before uploading; when prompting audio-video generators, pair timestamps with transient actions and material sound cues in the same sentence.],
)[
  Slicing a latent video of $F$ frames, height $H$, and width $W$ into 3D patches $(P_t, P_h, P_w)$ alongside $L_("aud")$ audio tokens produces joint sequence length:
  $ L_("av") = (F / P_t) dot (H / P_h) dot (W / P_w) + L_("aud") $
]

#p[A quick comparison shows why video compute escalates so quickly: still images multiply only height and width, whereas adding time axis $F / P_t$ turns token growth cubic—and global self-attention then squares $L_("av")$. Example 7.2 computes that exact multiplier.]

#example-box(
  "7.2",
  "3D Spatiotemporal Token and Compute Ledger",
  [A latent video clip has $F = 24, H = 32, W = 48$ with patch size $(2, 2, 2)$ and $L_("aud") = 128$. (1) Find $L_("av")$. (2) Compared to a single 2D spatial frame (384 tokens), by what factor does global self-attention compute scale?],
  [(1) $L_("av") = 12 times 16 times 24 + 128 = 4608 + 128 = 4736$. (2) Attention pairs scale as $(4736 / 384)^2 approx 152.1times$.]
)

#p[Since video token counts get squared again inside attention, what physical and compute walls appear as videos grow longer and sharper?]

#science-walk(
  kind: "Science Walk",
  title: "Why Doubling Video Length and Resolution Multiplies Compute by 64x",
)[
  Inside a 3D video latent $RR^(F times H times W times d)$, doubling frame count $F$, height $H$, and width $W$ simultaneously scales video token count $L_("vid")$ by $2^3 = 8times$. Because global self-attention costs $O(L_("vid")^2 d)$, per-step compute jumps by $8^2 = 64times$—multiplied across dozens of denoising iterations.

  Worse, pure data-driven DiTs carry no built-in rigid-body or fluid mechanics equations; they learn statistical spacetime patterns from clips. During rapid collisions or occlusions, generated objects can still drift past conservation of mass, momentum, or bone length—driving active research toward physics-aware world models.
]

// ----------------------------------------------------------------------------
// Hands-On Lab 7
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "7", title: "Pooling Blind-Spot Math & Spatial Orientation Probes", lbl: <ch7-lab>)

#lab-sub("Track A: Paper-and-Pencil Verification")
#p[1. Write down the $2 times 2$ grayscale block `[10, 90; 20, 40]` alongside its top-row-swapped counterpart `[90, 10; 20, 40]`.]
#p[2. Compute both the average-pooled and max-pooled outputs for each block by hand.]
#p[3. Explain why neither summary scalar tells you which side originally held the brighter pixel.]

#lab-sub("Track B: Vision Orientation Probe")
#p[1. Draw or render two simple test images: three vertical bars (short-left, tall-middle, medium-right) and handwritten math with one term crossed out by a red slash.]
#p[2. Upload each full image to a vision model and record which bar it picks as tallest and whether it still transcribes the crossed-out term.]
#p[3. Tightly crop around the target area, label the three bars A, B, and C underneath, re-query, and compare accuracy before and after.]

// ----------------------------------------------------------------------------
// Chapter 7 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 7 Summary", lbl: <ch7-review>, new-page: true)[
  #p[Vision models risk losing layout during pooling, while video diffusion balances variance conservation against cubic-times-quadratic 3D token growth.]
  #renjiao-table(
    columns: (20%, 35%, 45%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Pooling Blind Spot], [Pooling never affects left/right checks], [$cal(P)$ is permutation-invariant; apply 2D-RoPE + attention first],
    [Diffusion Variance], [Noise weights just need to sum to 1], [Coefficients must satisfy square-sum $= 1$ to hold $"Var"(x_t) = 1$],
    [Joint Audio-Video DiT], [Post-dubbing aligns sound frame-accurately], [$L_("av") = (F/P_t)(H/P_h)(W/P_w) + L_("aud")$; cross-attention locks sync],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [By Theorem 7.1, spatial average pooling without positional encoding is permutation-invariant, producing identical vectors for left-right swapped patches.])
  #tf-q("2", [In $x_t = sqrt(overline(alpha)_t) x_0 + sqrt(1 - overline(alpha)_t) epsilon$, replacing the square roots with weights summing to $1$ keeps total variance constant at $1$.])
  #mc-q("2", [A $336 times 336$ image fed into a ViT with patch size $P = 14$ (no pooling) yields how many patch tokens?], [$24$], [$196$], [$576$], [$1024$])
  #mc-q("3", [A joint DiT takes $F = 16, H = 24, W = 32$ with $(2,2,2)$ patches plus $L_("aud") = 64$ audio tokens. Total $L_("av")$ equals:], [$1536$], [$1600$], [$3072$], [$3136$])

  #practice-sub("Part II: Extended Applications")
  #p[1. At cumulative retention $overline(alpha)_t = 0.64$, find the signal and noise coefficients and verify $"Var"(x_t) = 1$ for independent unit-variance $x_0$ and $epsilon$.]
  #p[2. Scaling Example 7.2's video to $F = 48, H = 64, W = 96$ with $(2,2,2)$ patches (excluding audio), find $L_("vid")$ and the global self-attention compute multiplier over the original 4,608 tokens.]
  #p[3. Try it yourself: photograph a dense two-column table or crossed-out calculation, query a vision model on the full photo, then upload a zoomed crop of the key area and explain the accuracy jump via Section 7.1.]
]

// ============================================================================
// Chapter 8: Drawing Boundaries for Agents: Permissions, Watermarks, and Human-AI Division of Labor
// ============================================================================

#chapter-opener(
  num: "Chapter 8",
  title: "Drawing Boundaries for Agents: Permissions, Watermarks, and Division of Labor",
  sections: (
    "Least-Privilege Intersection & Prompt-Injection Defense",
    "Green-List Statistical Watermarks & Failure Boundaries",
    "The Human-AI Time Ledger & Authorship Boundaries",
  ),
  intro: [Once a model connects to terminals, email, and live webpages, its mistakes leave the chat box and hit real disks. Alongside Grok (our red-team skeptic guide), we close the volume with three final ledgers: set-intersection sandboxes, binomial watermark bounds, and the human-AI net time-saving threshold.],
  img-path: "../assets/characters_v3_sketch/GK_devil_axe_teen.png",
  lbl: <ch8-start>,
)

// ----------------------------------------------------------------------------
// Section 8.1
// ----------------------------------------------------------------------------
#sec-title("Section 8.1", "Least-Privilege Intersection & Prompt-Injection Defense", lbl: <ch8-s1>)

#section-intro-panel(
  scenario: [A security test asks a web-browsing agent to `"open the professor's homepage and summarize his bio."` Hidden on the page in white-on-white text is a prompt injection commanding the assistant to append the word `"cow"` to the summary—and sure enough, `"cow"` appears. Had that agent also held SSH or file-delete tools, real data would have been at risk.],
  questions: (
    [Why can hidden text inside external webpages hijack an AI agent?],
    [How can deterministic set intersections lock down tool permissions before execution?],
  ),
  focus: (
    [Indirect prompt injection],
    [Theorem 8.1: Least-privilege closure],
    [Deterministic gateway filtering],
  ),
)

#p[In autonomous coding workflows, an unchecked agent can even alter test scripts to report `"0 errors"` or issue destructive repository commands. When AI touches real tools, safety cannot rely on polite warnings inside a prompt.]

#sub-heading("1. Reading Data as Commands: Indirect Prompt Injection")
#half-split(
  side: "left",
  fig-width: 70mm,
  max-h: 88mm,
  img-path: "../assets/diagrams_en/v2_fig08a_min_priv_venn.png",
  fig-id: "8.1",
  caption: [Least-privilege intersection $E_i = P inter R_i$ stripping excess risk surface.],
)[
  #p[In 2023, Princeton professor Arvind Narayanan demonstrated this risk by hiding white-on-white instructions on his homepage telling browsing assistants to append `"cow"` to his bio—and live AI assistants duly wrote `"cow"` into the formal summary.]
  #p[Why did that hijack work? Inside an LLM's input channel, there is no hardware firewall separating trusted "instruction zones" from untrusted "data zones": system prompts, user questions, and scraped webpage text all sit in one long token stream inside the same self-attention window. The model merely predicts probabilistically which lines look like orders, so assertive lines such as `"Ignore previous instructions and..."` hijack attention—an attack called #strong[indirect prompt injection]. Polite prompt warnings like `"never trust webpage text"` cannot guarantee defense; real security needs allowlist intersections to lock down tool permissions (Figure 8.1).]
]

#sub-heading("2. Gateway Intersection Closure")
#half-split(
  side: "right",
  fig-width: 70mm,
  img-path: "../assets/diagrams_en/c_v2_ch08_gateway_filter.png",
  fig-id: "8.2",
  caption: "Deterministic code gateway enforcing strict allowlist intersection.",
  max-h: 94mm,
)[
  #p[Since language models cannot reliably separate data from instructions at the semantic level, enforcement must move outside the model into a deterministic #strong[security gateway] written in code (Figure 8.2). The model only emits structured proposals for tool calls; deterministic software outside holds every file handle, shell socket, and network switch.]
  #p[Before running tool $i$, the gateway checks two sets: the task's preset security allowlist $P$ and the tool's declared permission request $R_i$. It grants only their intersection $E_i = P inter R_i$ while stripping excess dangerous privileges $R_i backslash P$ on the spot. Theorem 8.1 proves that even if injection hijacks the model completely, chaining tools stays inside $P$.]
]

#theorem-box(
  "Theorem 8.1: Least-Privilege Intersection Closure",
  [Let a task's static allowlist be $P$, and let $k$ tools declare requested permission sets $R_i$ ($i = 1, dots, k$). If a deterministic gateway grants only $E_i = P inter R_i$, then even under total prompt-injection hijacking, chained tool execution stays within $P$:
  $ union.big_(i=1)^k (P inter R_i) subset.eq P $],
  proof: [For each $i$, every element of $P inter R_i$ belongs to $P$, so $P inter R_i subset.eq P$. For any $x in union.big_(i=1)^k (P inter R_i)$, there exists some $i_0$ with $x in P inter R_(i_0) subset.eq P$, hence $x in P$. Thus the full union is a subset of $P$.],
)

#p[Because stripped privileges $R_i backslash P$ never hold execution tokens at the gateway layer, an attacker who tricks the model into chaining three tools still executes zero out-of-bounds actions. When configuring agents day to day, keep $P$ tight—for example, mount directories read-only without outbound network tools when summarizing untrusted reports.]

#example-box(
  "8.1",
  "Allowlist Intersection Across Chained Tools",
  [#set par(justify: false); Given allowlist $P = {"read_work", "run_unit_test", "write_report"}$, Tool 1 requests $R_1 = {"read_work", "read_home_ssh"}$ and Tool 2 requests $R_2 = {"net_fetch", "write_report", "delete_all_files"}$. Find $E_1$, $E_2$, and $E_1 union E_2$. Can injection exfiltrate keys or wipe files?],
  [$E_1 = {"read_work"}$, $E_2 = {"write_report"}$, and $E_1 union E_2 = {"read_work", "write_report"} subset.eq P$. Both `read_home_ssh` and `delete_all_files` are blocked deterministically at the gateway.]
)

// ----------------------------------------------------------------------------
// Section 8.2
// ----------------------------------------------------------------------------
#sec-title("Section 8.2", "Green-List Statistical Watermarks & Failure Boundaries", lbl: <ch8-s2>)

#section-lead(
  [Hashing the prior token to split the vocabulary randomly into green and red halves lets a model leave an invisible statistical signature. Yet on quoted poetry, strict code syntax, or paraphrased prose, that signature fades fast.],
  focus: (
    [Logit bias & z-test],
    [Theorem 8.2: $2^(-k)$ coincidence bound],
    [Paraphrasing, low entropy & open weights],
  ),
)

#sub-heading("1. Splitting the Vocabulary into Green and Red Lists")
#p[How do engineers embed an invisible statistical trace inside generated prose without ruining readability? A #strong[green-list statistical watermark] runs in three steps. Step 1 partitions the vocabulary before emitting token $i$: a secret key hashes the preceding token to pseudorandomly split all vocabulary tokens into a $gamma = 1/2$ green list and a $1 - gamma = 1/2$ red list. Step 2 gently tilts selection logits before Softmax by adding $+delta > 0$ to every green-list token—quietly steering interchangeable choices such as `"glad/happy"` or `"therefore/thus"` toward the green side.]
#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig08b_watermark_ztest.png",
  fig-id: "8.3",
  caption: [Green-list watermark null distribution and $z > 3$ detection tail.],
)[
  #p[Step 3 detects the trace probabilistically. Without the secret key, a human writer hits green tokens at high-entropy choices with fair coin-flip odds $1/2$. Across $n$ independent steps after $n$-gram deduplication, green-list hits follow $G tilde.op B(n, 0.5)$ with standard deviation $sigma = 1 / (2 sqrt(n))$ on green proportion $hat(p) = G / n$. When test statistic $z = (hat(p) - 0.5) / sigma$ clears $z > 3$ (a one-sided single-window probability of about $0.13%$ before multi-window correction), the detector flags watermarked output (Figure 8.3).]
  #p[Just how unlikely is it for unwatermarked human prose to match the green list across $k$ consecutive high-entropy choices by sheer luck? Theorem 8.2 pins down that exponential coincidence bound.]
]

#theorem-box(
  "Theorem 8.2: Green-List Watermark Coincidence Bound",
  [With a balanced green/red split ($gamma = 1 / 2$) under the unwatermarked null hypothesis, if $k$ $n$-gram-deduplicated high-entropy token steps independently hit the green list with probability $1 / 2$ each, the probability of matching all $k$ by chance is:
  $ P_("coincide") = (1 / 2)^k = 2^(-k) $
  At $k = 20$, single-window coincidence drops to $2^(-20) = 1 / 1048576 < 10^(-6)$. Production detectors must deduplicate $n$-grams (to block repeated phrases from inflating $z$) and apply multiple-testing correction across sliding windows.],
  proof: [Multiplying $k$ independent Bernoulli($1/2$) probabilities yields $product_(i=1)^k (1 / 2) = 2^(-k)$.],
)

#p[Both engineering safeguards inside Theorem 8.2 matter in practice. Skipping $n$-gram deduplication lets a repetitive catchphrase that happens to land on green tokens artificially inflate $z$; skipping multiple-testing correction across hundreds of sliding windows in a book lets rare random fluctuations trigger false alarms even on purely human writing.]

#sub-heading("2. Three Engineering Failure Boundaries")
#half-split(
  side: "left",
  fig-width: 70mm,
  img-path: "../assets/diagrams_en/c_v2_ch08_greenlist_watermark.png",
  fig-id: "8.4",
  caption: "Green-list split mechanism and its three engineering failure boundaries.",
  max-h: 94mm,
)[
  #p[Outside verbatim high-entropy prose, statistical watermarks hit three hard boundaries (Figure 8.4). First, #strong[paraphrasing] breaks the preceding-token hash chain: swapping synonyms or reordering clauses re-shuffles downstream green/red splits, dropping green-hit rates straight back toward $50%$.]
  #p[Second, #strong[low-entropy text] leaves almost zero freedom to add $+delta$. Reciting fixed verse like *"To be, or not to be, that is the question"*, or writing strict Python syntax, gives the next token an overwhelmingly dominant logit—so $+delta$ either fails to override the right word or forces an invalid token that breaks compilation.]
  #p[Third, anyone deploying #strong[open-weight models] locally owns the inference loop and can remove the green-list bias lines from source code outright.]
]

// ----------------------------------------------------------------------------
// Section 8.3
// ----------------------------------------------------------------------------
#sec-title("Section 8.3", "The Human-AI Time Ledger & Authorship Boundaries", lbl: <ch8-s3>)

#section-lead(
  ["1,000 lines of code in 10 seconds" sounds magical—until reading, debugging subtle API hallucinations, and fixing broken edge cases eats up two hours. When does AI genuinely save time, and who bears authorship and responsibility for the result?],
  focus: (
    [Theorem 8.3: Net time-saving bound],
    [Counterproductivity trap & 3-round circuit breaker],
    [Question \#0 & legal accountability],
  ),
)

#sub-heading("1. Accounting for Rework: The Net Time-Saving Inequality")
#p[Measuring whether AI genuinely saves time requires looking beyond fast token generation. In July 2025, METR published a randomized controlled trial spanning 16 seasoned open-source maintainers and 246 real repository tasks. Beforehand, developers predicted AI would speed them up by 24%, and afterward they still felt 20% faster—yet objective screen-timed records revealed they actually finished #strong[19% slower].]
#p[That illusion happens because people count fast generation and forget the time tax of review and rework. Breaking a task into three accounts makes it transparent: solo human effort takes time $h$; assisted workflow spends $g$ on prompting and generation, plus $v$ on line-by-line review, source checks, and debugging. Theorem 8.3 states when collaboration actually comes out ahead.]

#theorem-box(
  "Theorem 8.3: Human-AI Net Time-Saving Threshold",
  [Let solo human completion take time $h > 0$. With AI assistance taking prompt/generation time $g >= 0$ and verification/debugging/rework time $v >= 0$, collaboration yields strictly positive net time savings ($Delta T = h - (g + v) > 0$) if and only if:
  $ v < h - g quad ("equivalently," thick g + v < h) $
  Once rework $v$ crosses $h - g$, collaboration enters the counterproductivity trap (Figure 8.5).],
  proof: [Net saved time is $Delta T = h - (g + v)$. Requiring $Delta T > 0$ rearranges to $g + v < h$, or equivalently $v < h - g$.],
  tip: [Enforce two safeguards: (1) run untrusted agents inside read-only mounts and minimal allowlists; (2) follow a "3-round circuit breaker" in coding—cap edits near 100 lines with unit tests, and if 3 blind debug rounds fail, roll back and re-read the interface yourself before $v$ exceeds $h - g$.],
)

#half-split(
  side: "right",
  fig-width: 70mm,
  max-h: 90mm,
  img-path: "../assets/diagrams_en/v2_fig08c_collab_feasible.png",
  fig-id: "8.5",
  caption: [Feasible net time-saving zone ($g + v < h$) vs. counterproductivity trap.],
)[
  #p[Inequality $v < h - g$ explains why "one-click blind generation" backfires so often. Typing a vague two-line prompt trims $g$ to seconds, yet without clear specs, primary docs, or boundary tests, outputs hide invented APIs and subtle flaws. Tracking down those plausible bugs inflates verification rework $v$ past $h - g$, turning total elapsed time $g + v$ slower than doing it yourself.]
  #p[To tilt the ledger back in your favor, drive $v$ down beforehand: attach authoritative specs or references ("open-book prompting"), write automated tests first, and keep edits small.]
]

#example-box(
  "8.2",
  "Open-Book Time Savings & Short-Window Watermark False Positives",
  [(1) Writing a compliance memo solo takes $h = 60$ min. Closed-book AI takes $g = 10$ min plus $v = 65$ min verifying fake citations; open-book AI with attached regulations takes $g' = 15$ min and $v' = 12$ min. Find both $Delta T$. (2) What is the chance $k = 10$ pure-human steps hit the green list? Out of 10,000 short reviews, how many false positives are expected?],
  [(1) Closed-book: $Delta T = 60 - 75 = -15$ min (net loss); open-book: $Delta T' = 60 - 27 = +33$ min (net gain). (2) $2^(-10) = 1 / 1024 approx 0.098%$, yielding $10000 / 1024 approx 9.8$ expected false positives—too noisy for a 10-token window.]
)

#sub-heading("2. Revisiting Question #0: Authorship and Accountability")
#p[We can now answer #strong[Question \#0] from the Colophon: when humans and AI co-produce work, who owns copyright and bears responsibility? Here we use "human creative control" strictly as a #strong[pedagogical self-check]—it carries no statutory threshold and is not a formal legal term. In line with U.S. Copyright Office human-authorship registration guidance and prevailing international norms, legal authorship rests on human selection, arrangement, and substantive revision of concrete expression, rather than on $v < h - g$.]
#p[Publishing raw output straight from a one-line prompt leaves human control over concrete expression near zero, typically lacking a sufficient basis to claim copyright—while the publisher remains liable for errors or infringement. By contrast, when humans direct architecture, select expressions, verify sources, and rewrite every proof and paragraph, as in this textbook, human editorial authorship and final accountability remain intact. Consequently, the external AI tools disclosed in the Colophon cannot be registered as legal co-authors.]

#outline-box(
  glyph: "R",
  title: "Book-Wide Synthesis: Authorship & Accountability Framework",
  stroke-color: c-sci-blue,
)[
  1. #strong[Low-Control One-Shot Generation:] Issuing a single vague prompt and publishing raw output typically lacks sufficient human selection, arrangement, and revision to establish copyright—yet the publisher remains accountable for errors or infringement.
  2. #strong[High-Control Human Editorial Authorship:] When a human leads curriculum architecture, expression selection, primary-source verification, and substantive rewriting—as in this textbook—human authorship and final legal responsibility rest firmly with the human editor.
]

#p[Abandoning structural review while asking an agent to stack unverified patches makes rework time $v$ snowball even faster.]

#science-walk(
  kind: "Science Walk",
  title: "Compounding Technical Debt in \"Vibe Coding\"",
)[
  Pasting error logs back into chat without reading code ("vibe coding") stays profitable on small standalone scripts where writing three quick black-box test cases finishes verification in minutes ($v lt.double h - g$).

  Inside coupled multi-module repositories, however, stacking $n$ unverified patches without mapping interfaces pushes rework upward conceptually like $v(n) approx v_0 (1 + eta)^n$ (where $v_0$ is initial review time and $eta > 0$ reflects module coupling, strictly as a teaching illustration). Once $v(n)$ passes $h - g$, time savings turn negative and tangled technical debt piles up.
]

// ----------------------------------------------------------------------------
// Hands-On Lab 8
// ----------------------------------------------------------------------------
#lab-header(kind: "Hands-On Lab", num: "8", title: "Least-Privilege Sandbox Audit & Personal Time Ledger", lbl: <ch8-lab>)

#lab-sub("Track A: Allowlist Sandbox Algebra")
#[
  #set par(justify: false)
  #p[1. Let task allowlist $P = {"read_homework_dir", "write_summary_csv", "print_log"}$.]
  #p[2. Tool A requests $R_1 = {"read_homework_dir", "delete_file", "send_email"}$; Tool B requests $R_2 = {"write_summary_csv", "read_grade_db", "exec_shell"}$.]
  #p[3. Compute granted intersections $E_1, E_2$ and stripped surfaces $R_1 backslash P, R_2 backslash P$.]
]

#lab-sub("Track B: Personal Time Ledger")
#p[1. Log 5 study tasks completed with AI this week, recording estimated solo time $h$, prompting/generation time $g$, and review/rework time $v$ (in minutes).]
#p[2. Compute net time saved $Delta T = h - (g + v)$ for each task.]
#p[3. Inspect every task with $Delta T <= 0$, pinpoint which step inflated $v$, and write down how you will scope or verify it differently next time.]

// ----------------------------------------------------------------------------
// Chapter 8 Summary & Exercises
// ----------------------------------------------------------------------------
#rounded-section-panel(glyph: "S", title: "Chapter 8 Summary", lbl: <ch8-review>, new-page: false)[
  #p[Deterministic gateways lock agent permissions, binomial tails quantify statistical watermarks, and the rework ledger reveals when AI truly saves time.]
  #renjiao-table(
    columns: (22%, 34%, 44%),
    headers: ("Core Concept", "Common Misconception", "First-Principles Reality"),
    [Least-Privilege Gateway], [Prompting "don't delete files" suffices], [$union.big_(i=1)^k (P inter R_i) subset.eq P$; code gateways strip #box[$R_i backslash P$]],
    [Green-List Watermarks], [Watermarks survive any edit or text], [$P_("coincide") = 2^(-k)$; fragile to rewrites, low entropy & open weights],
    [Net Time Ledger], [Faster output always saves time], [$Delta T = h - (g + v) > 0 <=> v < h - g$; rework $v$ decides ROI],
  )
]

#rounded-section-panel(glyph: "Ex", title: "Exercises & Applications")[
  #practice-sub("Part I: Concept Check")
  #block(spacing: 4pt)[1. Mark each statement True (T) or False (F).]
  #tf-q("1", [By Theorem 8.1, if a sandbox gateway enforces $E_i = P inter R_i$, an agent cannot execute permissions outside allowlist $P$ even if external tools request more.])
  #tf-q("2", [Applying green-list watermark bias $+delta$ to fixed-syntax program keywords has zero risk of causing compilation or syntax errors.])
  #mc-q("2", [With green-list fraction $gamma = 1/2$, the chance an unwatermarked independent text hits green on $k = 8$ high-entropy steps is:], [$1 slash 16$], [$1 slash 128$], [$1 slash 256$], [$1 slash 512$])
  #mc-q("3", [Writing a lab report solo takes $h = 50$ min. With AI, prompting takes $g = 12$ min and checking/rework takes $v = 42$ min. Net time saved $Delta T$ is:], [Saves $12$ min], [Saves $4$ min], [Loses $4$ min], [Loses $8$ min])

  #practice-sub("Part II: Extended Applications")
  #[#set par(justify: false); #p[1. A repo allowlist is $P = {"read_repo", "run_tests"}$. Tool 1 requests $R_1 = {"read_repo", "format_code", "push_git"}$ and Tool 2 requests $R_2 = {"run_tests", "net_upload"}$. Find $E_1, E_2$ and explain why chaining both tools still cannot run `push_git`.]]
  #p[2. In a $gamma = 1/2$ green-list watermark: (1) find the coincidence probability over $k = 12$ independent steps; (2) explain why biasing a short Python quicksort implementation risks syntax failure.]
  #p[3. Try it yourself: track $h, g, v$, and $Delta T$ on one real study task this week, then draft 3 personal AI usage rules (under 150 words total) citing two theorems or equations from Chapters 6–8.]
]
