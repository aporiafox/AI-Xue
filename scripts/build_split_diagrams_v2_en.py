# -*- coding: utf-8 -*-
"""
AI-Xue (Volume 2, English Edition): 17 Standalone High-Resolution Technical Diagrams
Outputs to assets/diagrams_en/ at 300 DPI on warm paper background (#FFFDF9).
"""

import sys
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle
import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_real_diagrams as brd
from build_real_diagrams import (
    BG_PAPER,
    BG_WARM,
    INK,
    MUTED,
    BORDER,
    AMBER,
    AMBER_MID,
    AMBER_TINT,
    AMBER_DEEP,
    BLUE,
    BLUE_MID,
    BLUE_TINT,
    BLUE_DEEP,
    SLATE_BLUE_TINT,
    OCHRE_RED,
    OCHRE_RED_MID,
    OCHRE_RED_TINT,
    get_font,
    HiResCanvas,
    style_ax,
)

OUT_DIR_EN = SCRIPT_DIR.parent / "assets" / "diagrams_en"
OUT_DIR_EN.mkdir(parents=True, exist_ok=True)
brd.OUT_DIR = OUT_DIR_EN

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Microsoft YaHei", "SimHei"],
    "axes.unicode_minus": False,
    "mathtext.fontset": "stix",
})

INK_ON_DARK = BG_PAPER


def save_mpl_exact(fig, filename, target_w, target_h):
    """Save Matplotlib figure as exact pixel size & 300 DPI RGB PNG on #FFFDF9."""
    out_path = OUT_DIR_EN / filename
    fig.savefig(out_path, dpi=fig.get_dpi(), facecolor=BG_PAPER)
    plt.close(fig)
    with Image.open(out_path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (target_w, target_h):
            rgb = rgb.resize((target_w, target_h), Image.Resampling.LANCZOS)
        rgb.save(out_path, format="PNG", dpi=(300, 300))
    return out_path


# ============================================================================
# 1. v2_fig01a_bpe_tokens.png (1950x1160, wide)
# ============================================================================
def build_v2_fig01a():
    W, H = 1950, 1160
    c = HiResCanvas(W, H)

    c.text((64, 32), "Byte Pair Encoding (BPE): Subword Chunking & Token ID Mapping",
           font=get_font("bold", 34), fill=INK)

    def draw_token_chip(x0, y0, surface, tid_str, bg_c, border_c, txt_c=INK):
        f_surf = get_font("monobold" if surface.isascii() else "bold", 27)
        f_id = get_font("mono", 23)
        w1, _ = c.measure_text(surface, f_surf)
        w2, _ = c.measure_text(tid_str, f_id)
        w = max(w1, w2) + 46
        h = 104
        c.card((x0, y0, x0 + w, y0 + h), radius=12, fill=bg_c, outline=border_c, width=2.2)
        c.text((x0 + w / 2, y0 + 31), surface, font=f_surf, fill=txt_c, anchor="mm")
        c.line([(x0 + 10, y0 + 58), (x0 + w - 10, y0 + 58)], fill=border_c, width=1.4)
        c.text((x0 + w / 2, y0 + 81), tid_str, font=f_id, fill=MUTED, anchor="mm")
        return x0 + w + 18

    # Case 1: strawberry
    c.card((64, 102, 1886, 422), radius=16, fill=BG_WARM, outline=BORDER, width=1.8)
    c.text((96, 128), "1. English Subword Merging: Why Models Miscount 'r' in strawberry",
           font=get_font("bold", 27), fill=AMBER)
    c.text((96, 232), "strawberry ->", font=get_font("monobold", 27), fill=INK, anchor="lm")
    cx = 408
    cx = draw_token_chip(cx, 180, "str", "ID: 1182", BLUE_TINT, BLUE, BLUE)
    cx = draw_token_chip(cx, 180, "aw", "ID: 675", AMBER_TINT, AMBER, AMBER)
    cx = draw_token_chip(cx, 180, "berry", "ID: 15717", BG_PAPER, BLUE_MID, BLUE_DEEP)
    c.multiline(96, 308,
                "Mechanism: The input layer receives three atomic integer IDs [1182, 675, 15717], not 10 separate letters. Without explicit letter-by-letter unpacking, the model cannot directly see inside each merged token.",
                get_font("reg", 24), 1756, fill=INK, line_gap=10)

    # Case 2: 9.11 vs 9.9
    c.card((64, 448, 1886, 788), radius=16, fill=BLUE_TINT, outline=BLUE_MID, width=1.8)
    c.text((96, 474), "2. Asymmetric Numeric Splitting: Why 9.11 and 9.9 Look Different to a Model",
           font=get_font("bold", 27), fill=BLUE)

    c.text((96, 580), "9.11 ->", font=get_font("monobold", 27), fill=INK, anchor="lm")
    cx = 260
    cx = draw_token_chip(cx, 528, "9", "ID: 24", BG_PAPER, BLUE, INK)
    cx = draw_token_chip(cx, 528, ".", "ID: 13", "#EFECE4", MUTED, INK)
    cx = draw_token_chip(cx, 528, "11", "ID: 806", OCHRE_RED_TINT, OCHRE_RED, OCHRE_RED)

    c.text((960, 580), "9.9 ->", font=get_font("monobold", 27), fill=INK, anchor="lm")
    cx2 = 1110
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", BG_PAPER, BLUE, INK)
    cx2 = draw_token_chip(cx2, 528, ".", "ID: 13", "#EFECE4", MUTED, INK)
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", AMBER_TINT, AMBER, AMBER)

    c.multiline(96, 658,
                "Mechanism: Tokenizers often merge two digits (11 -> ID: 806) while keeping 9 single. Combined with software version priors (v3.11 > v3.9), models frequently misjudge 9.11 > 9.9.",
                get_font("reg", 24), 1756, fill=INK, line_gap=10)

    # Case 3: Cross-lingual UTF-8 CJK example (kept intentionally!)
    c.card((64, 814, 1886, 1122), radius=16, fill=SLATE_BLUE_TINT, outline=BORDER, width=1.8)
    c.text((96, 840), "3. Multi-Byte CJK Phrase Compression vs. UTF-8 Byte Fallback",
           font=get_font("bold", 27), fill=BLUE_DEEP)
    c.text((96, 944), "ZH: 人工智能改变教育 ->", font=get_font("bold", 26), fill=INK, anchor="lm")
    cx3 = 460
    cx3 = draw_token_chip(cx3, 892, "人工智能", "ID: 104307", BG_PAPER, BLUE, BLUE)
    cx3 = draw_token_chip(cx3, 892, "改变", "ID: 100644", BG_PAPER, BLUE_MID, BLUE_DEEP)
    cx3 = draw_token_chip(cx3, 892, "教育", "ID: 100405", BG_PAPER, AMBER, AMBER)
    c.multiline(96, 1020,
                "Advantage: Optimized vocabularies encode common phrases as 1 token (saving KV memory), while rare glyphs fall back to raw UTF-8 bytes—eliminating [UNK] tokens.",
                get_font("reg", 24), 1756, fill=INK, line_gap=10)

    return c.save("v2_fig01a_bpe_tokens.png")


# ============================================================================
# 2. v2_fig01b_cosine_circle.png (1200x1240, half)
# ============================================================================
def build_v2_fig01b():
    fig, ax = plt.subplots(figsize=(5.4545, 5.6363), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.04, right=0.96, top=0.90, bottom=0.04)
    ax.set_aspect("equal")
    ax.set_facecolor(BG_PAPER)

    fig.suptitle(r"Unit-Vector Dot Product $\cos\theta$ & Chord Length",
                 fontsize=14.6, fontweight="bold", color=INK, y=0.96)

    ang_full = np.linspace(-0.22 * np.pi, 0.72 * np.pi, 400)
    ax.plot(np.cos(ang_full), np.sin(ang_full), color="#A89F92", lw=2.0, linestyle="-")
    ang_rest = np.linspace(0.72 * np.pi, 1.78 * np.pi, 300)
    ax.plot(np.cos(ang_rest), np.sin(ang_rest), color="#DFDAD0", lw=1.3, linestyle="--")

    ax.axhline(0, color="#968D80", lw=1.2)
    ax.plot([0, 0], [-0.26, 1.15], color="#968D80", lw=1.2)
    ax.plot(0, 0, "o", color=INK, markersize=6.5, zorder=6)
    ax.text(-0.06, -0.06, "$O(0,0)$", fontsize=12.6, color=INK, ha="right", va="top")

    theta = np.deg2rad(54.0)
    ux, uy = 1.0, 0.0
    vx, vy = np.cos(theta), np.sin(theta)

    ax.annotate("", xy=(ux, uy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_length=0.75,head_width=0.40", color=BLUE_DEEP, lw=3.0))
    ax.annotate("", xy=(vx, vy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_length=0.75,head_width=0.40", color=BLUE, lw=3.0))

    ax.plot([vx, vx], [0, vy], linestyle="--", color=AMBER, lw=2.0)
    ax.plot([0, vx], [0, 0], color=AMBER, lw=4.8, solid_capstyle="butt", zorder=4)
    ax.plot(vx, 0, "s", color=AMBER, markersize=6.5, zorder=6)
    ax.text(vx / 2 + 0.14, -0.14, r"Projection $u \cdot v = \cos\theta$",
            fontsize=12.2, color=AMBER, ha="center", fontweight="bold")
    ax.text(vx - 0.04, vy / 2, r"$\sin\theta$", fontsize=13.0, color=MUTED, ha="right", va="center")

    ax.plot([ux, vx], [uy, vy], color=OCHRE_RED, lw=3.2, zorder=5)
    mid_cx, mid_cy = (ux + vx) / 2, (uy + vy) / 2
    ax.annotate(r"Chord $\|u-v\|_2$" + "\n" + r"$=\sqrt{2(1-\cos\theta)}$",
                xy=(mid_cx, mid_cy), xytext=(0.94, 0.44),
                fontsize=12.0, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.26", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.2),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))

    arc_t = np.linspace(0, theta, 80)
    r_arc = 0.28
    ax.plot(r_arc * np.cos(arc_t), r_arc * np.sin(arc_t), color=AMBER, lw=2.2)
    ax.text(0.36 * np.cos(theta / 2), 0.36 * np.sin(theta / 2), r"$\theta$",
            fontsize=14.0, color=AMBER, fontweight="bold")

    ax.text(1.04, -0.06, r"$u=(1,0)$" + "\n" + r"$\|u\|_2=1$",
            fontsize=12.0, color=BLUE_DEEP, fontweight="bold", va="top", ha="left")
    ax.text(vx + 0.04, vy + 0.05, r"$v=(\cos\theta,\sin\theta)$" + "\n" + r"$\|v\|_2=1$",
            fontsize=12.0, color=BLUE, fontweight="bold", va="bottom", ha="left")

    ax.text(-0.46, 1.47,
            r"$\|u-v\|_2^2 = \|u\|_2^2 + \|v\|_2^2 - 2(u\cdot v) = 2(1-\cos\theta)$" + "\n"
            + r"Max Cosine Similarity $\Longleftrightarrow$ Min Euclidean Distance",
            fontsize=11.4, color=INK, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.30", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2))

    ax.set_xlim(-0.52, 1.72)
    ax.set_ylim(-0.28, 1.54)
    ax.axis("off")

    return save_mpl_exact(fig, "v2_fig01b_cosine_circle.png", 1200, 1240)


# ============================================================================
# 3. v2_fig02a_causal_mask.png (1200x1220, half)
# ============================================================================
def build_v2_fig02a():
    fig, ax_m = plt.subplots(figsize=(5.4545, 5.5454), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.20, right=0.92, top=0.88, bottom=0.14)

    tokens = ["Find", "all", "roots", "of", "x²", "=4"]
    mat = np.array([
        [1.00, np.nan, np.nan, np.nan, np.nan, np.nan],
        [0.42, 0.58,   np.nan, np.nan, np.nan, np.nan],
        [0.18, 0.36,   0.46,   np.nan, np.nan, np.nan],
        [0.12, 0.22,   0.31,   0.35,   np.nan, np.nan],
        [0.08, 0.14,   0.20,   0.32,   0.26,   np.nan],
        [0.15, 0.09,   0.14,   0.24,   0.20,   0.18],
    ])

    cmap_b = LinearSegmentedColormap.from_list("v2_blue", [BLUE_TINT, BLUE_MID, BLUE, BLUE_DEEP], N=256)
    cmap_b.set_bad(color="#EDEAE2")

    ax_m.set_facecolor(BG_PAPER)
    ax_m.imshow(mat, cmap=cmap_b, vmin=0.0, vmax=1.0)
    ax_m.set_title("6×6 Causal Attention $A_{ij}$ (Row Sum = 1)",
                   fontsize=12.6, fontweight="bold", pad=12, color=INK, x=0.45)

    for i in range(6):
        for j in range(6):
            if j <= i:
                val = mat[i, j]
                tc = INK_ON_DARK if val >= 0.44 else INK
                ax_m.text(j, i, f"{val:.2f}", ha="center", va="center",
                          fontsize=12.0, fontweight="bold", color=tc)
            elif not (i <= 1 and j >= 2):
                ax_m.text(j, i, r"$-\infty$", ha="center", va="center",
                          fontsize=12.0, color=MUTED)
        ax_m.text(5.64, i, "Σ=1.0", ha="left", va="center",
                  fontsize=11.2, fontweight="bold", color=BLUE)

    ax_m.set_xticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.set_yticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.grid(which="minor", color=BG_PAPER, linestyle="-", linewidth=2.0)
    ax_m.tick_params(which="minor", bottom=False, left=False)

    ax_m.set_xticks(range(6))
    ax_m.set_xticklabels([f"$k_{j+1}$\n\"{t}\"" for j, t in enumerate(tokens)], fontsize=10.6)
    ax_m.set_yticks(range(6))
    ax_m.set_yticklabels([f"$q_{i+1}$ \"{t}\"" for i, t in enumerate(tokens)], fontsize=10.6)
    ax_m.set_xlim(-0.5, 6.85)
    ax_m.spines["right"].set_visible(False)
    ax_m.spines["top"].set_visible(False)
    ax_m.spines["left"].set_color("#968D80")
    ax_m.spines["bottom"].set_color("#968D80")

    ax_m.text(3.55, 0.72, "Upper-Triangular\nCausal Mask\n(No Future Peeking)", ha="center", va="center",
              fontsize=10.2, fontweight="bold", color=OCHRE_RED, zorder=6,
              bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.3, alpha=1.0))

    return save_mpl_exact(fig, "v2_fig02a_causal_mask.png", 1200, 1220)


# ============================================================================
# 4. v2_fig02b_kv_cache_mla.png (1950x1150, wide)
# ============================================================================
def build_v2_fig02b():
    W, H = 1950, 1150
    c = HiResCanvas(W, H)

    c.text((64, 32), "KV-Cache Compression: Standard MHA vs. GQA vs. DeepSeek MLA",
           font=get_font("bold", 34), fill=INK)

    # Left panel
    c.card((64, 108, 1010, 740), radius=16, fill=BG_WARM, outline="#9E9588", width=1.8)
    c.text((96, 136), "Cache Architecture per Layer per Token", font=get_font("bold", 28), fill=INK)

    rows = [
        (216, "Standard MHA", "Caches all 128 independent (K_t, V_t) heads", 8, OCHRE_RED_MID, OCHRE_RED),
        (388, "Grouped GQA-8", "16 query heads share 1 (K_t, V_t) group", 4, AMBER_MID, AMBER),
        (560, "DeepSeek MLA", "Low-rank latent c_t^(KV) in R^512", 1, BLUE, BLUE_DEEP),
    ]
    for ry, rname, rdesc, n_blk, bcol, tcol in rows:
        c.card((92, ry, 982, ry + 144), radius=12, fill=BG_PAPER, outline="#A89F92", width=1.7)
        c.text((116, ry + 42), rname, font=get_font("bold", 28), fill=tcol, anchor="lm")
        c.text((116, ry + 98), rdesc, font=get_font("reg", 22), fill=INK, anchor="lm")
        bx0 = 626
        if n_blk > 1:
            bw = 32 if n_blk == 8 else 54
            gap = 8 if n_blk == 8 else 14
            for bi in range(n_blk):
                x_b = bx0 + bi * (bw + gap)
                c.card((x_b, ry + 34, x_b + bw, ry + 110), radius=7, fill=bcol, outline=INK, width=1.5)
        else:
            c.card((bx0, ry + 34, bx0 + 216, ry + 110), radius=10, fill=bcol, outline=BLUE_DEEP, width=1.8)
            c.text((bx0 + 108, ry + 72), "Latent c_t^(KV)", font=get_font("bold", 23), fill=INK_ON_DARK, anchor="mm")

    # Left bottom takeaway
    c.card((64, 768, 1010, 1094), radius=16, fill=BLUE_TINT, outline=BLUE, width=1.8)
    c.pill((304, 816), "Why Does MLA Save 98.2% VRAM?", font=get_font("bold", 25), fill=BLUE, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.multiline(96, 870,
                "- Low-rank decoupling: Projects large K/V tensors into a 512-dim latent vector c_t^(KV), caching only the compressed latent and absorbing projection matrices during attention.\n"
                "- Engineering payoff: At 128K context and high concurrency, per-request KV memory drops to 1.76% of MHA (56.9x compression), dramatically lifting batch capacity.",
                get_font("reg", 24), 884, fill=INK, line_gap=8)

    # Right bar chart (log scale)
    fig, ax_b = plt.subplots(figsize=(4.45, 4.95), dpi=200, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.22, right=0.95, top=0.90, bottom=0.16)

    methods = ["MHA\n(128h)", "GQA-8\n(8g)", "MLA\n(Latent)"]
    kv_kb = [3904, 244, 68.6]
    cols_kv = [OCHRE_RED, AMBER, BLUE]
    xp = np.arange(3)

    bars = ax_b.bar(xp, kv_kb, width=0.46, color=cols_kv, edgecolor=INK, lw=1.3)
    style_ax(ax_b,
             title="KV Cache per Token (Log Scale)",
             ylabel="KV Cache (KB / token)",
             grid_axis="y",
             title_size=14.2, label_size=13.4, tick_size=12.2)
    ax_b.set_yscale("log")
    ax_b.set_xlim(-0.72, 2.72)
    ax_b.set_ylim(20, 22000)
    ax_b.set_xticks(xp)
    ax_b.set_xticklabels(methods, fontsize=11.6, fontweight="bold")
    ax_b.set_yticks([50, 250, 1000, 4000])
    ax_b.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())

    ann_kv = ["3904 KB\n(100% base)", "244 KB\n(6.25%)", "68.6 KB\n(-98.2%!)"]
    for b, v, an in zip(bars, kv_kb, ann_kv):
        ax_b.text(b.get_x() + b.get_width() / 2, v * 1.24, an, ha="center", va="bottom",
                  fontsize=12.4, fontweight="bold", color=BLUE_DEEP if "98.2%" in an else INK)

    ax_b.annotate("", xy=(2.0, 200), xytext=(0.0, 3904),
                  arrowprops=dict(arrowstyle="->", color=BLUE_DEEP, lw=2.0, linestyle="--",
                                  connectionstyle="arc3,rad=-0.22"))
    ax_b.text(1.18, 1340, "56.9x Smaller\n(-98.2%)", ha="center", va="center",
              fontsize=12.8, fontweight="bold", color=BLUE_DEEP,
              bbox=dict(boxstyle="round,pad=0.25", facecolor=BLUE_TINT, edgecolor=BLUE, lw=1.3))

    c.paste_mpl(fig, pos=(1028, 106), dpi=200)
    return c.save("v2_fig02b_kv_cache_mla.png")


# ============================================================================
# 5. v2_fig03a_softmax_temp.png (1200x1260, half)
# ============================================================================
def build_v2_fig03a():
    z = np.array([4.0, 3.0, 2.0, 1.0, 0.5])
    tok_names = ["$w_1$\n($z=4.0$)", "$w_2$\n($z=3.0$)", "$w_3$\n($z=2.0$)",
                 "$w_4$\n($z=1.0$)", "$w_5$\n($z=0.5$)"]

    def softmax_t(logits, temp):
        s = logits / temp
        e = np.exp(s - np.max(s))
        return e / np.sum(e)

    p_low  = softmax_t(z, 0.3)
    p_norm = softmax_t(z, 1.0)
    p_high = softmax_t(z, 2.5)

    fig, ax1 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.16)

    x = np.arange(len(z))
    w = 0.27
    b_low  = ax1.bar(x - w, p_low * 100,  width=w, color=OCHRE_RED, edgecolor=INK, lw=1.0, label=r"Low $T=0.3$ (Sharp / Greedy)")
    b_norm = ax1.bar(x,     p_norm * 100, width=w, color=BLUE,      edgecolor=INK, lw=1.0, label=r"Base $T=1.0$ (Default)")
    b_high = ax1.bar(x + w, p_high * 100, width=w, color=AMBER,     edgecolor=INK, lw=1.0, label=r"High $T=2.5$ (Flat / Diverse)")

    style_ax(ax1,
             title=r"Softmax Probabilities: $z=(4,3,2,1,0.5)$",
             xlabel="Candidate Tokens (Sorted by Raw Logit)",
             ylabel="Sampling Probability (%)",
             grid_axis="y",
             title_size=12.6, label_size=12.4, tick_size=11.6)

    ax1.text(b_low[0].get_x() + w / 2, p_low[0] * 100 + 2.2, f"{p_low[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.6, fontweight="bold", color=OCHRE_RED)
    ax1.text(b_norm[0].get_x() + w / 2 + 0.21, p_norm[0] * 100 + 2.5, f"{p_norm[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.6, fontweight="bold", color=BLUE)
    ax1.text(b_high[0].get_x() + w / 2 + 0.21, p_high[0] * 100 + 2.5, f"{p_high[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.6, fontweight="bold", color=AMBER)

    ax1.text(b_norm[1].get_x() + w / 2 - 0.08, p_norm[1] * 100 + 3.2, f"{p_norm[1]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.6, fontweight="bold", color=BLUE)
    ax1.text(b_high[2].get_x() + w / 2 + 0.08, p_high[2] * 100 + 2.5, f"{p_high[2]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.6, fontweight="bold", color=AMBER)

    ax1.set_xticks(x)
    ax1.set_xticklabels(tok_names, fontsize=11.8)
    ax1.set_ylim(0, 114)
    ax1.legend(loc="upper right", fontsize=11.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig03a_softmax_temp.png", 1200, 1260)


# ============================================================================
# 6. v2_fig03b_topp_nucleus.png (1200x1260, half)
# ============================================================================
def build_v2_fig03b():
    z = np.array([4.0, 3.0, 2.0, 1.0, 0.5])
    s = z / 1.0
    e = np.exp(s - np.max(s))
    p_norm = e / np.sum(e)
    cum_p = np.cumsum(p_norm) * 100.0

    fig, ax2 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    x = np.arange(len(z))
    keep_mask = [True, True, True, False, False]
    bar_colors_topp = [BLUE if km else "#DBD6CB" for km in keep_mask]

    ax2.bar(x, p_norm * 100, width=0.48, color=bar_colors_topp, edgecolor=INK, lw=1.0,
            label="Token prob. $p_i$ (T=1.0)")
    ax2.plot(x, cum_p, "-o", color=AMBER, linewidth=2.8, markersize=7.2, zorder=5,
             label=r"Cumulative $\sum_{j\leq i} p_j$")
    ax2.axhline(90.0, color=OCHRE_RED, linestyle="--", linewidth=2.0, zorder=4, label=r"Nucleus cutoff $p=90\%$")

    ax2.axvline(2.5, color=OCHRE_RED, linestyle=":", linewidth=2.0)
    ax2.axvspan(2.5, 4.58, color="#EFECE5", alpha=0.80, zorder=0)

    for xi, cp in zip(x, cum_p):
        x_off = -0.10 if xi == 0 else 0.0
        ax2.text(xi + x_off, cp + 3.6, f"{cp:.1f}%", ha="center", va="bottom",
                 fontsize=12.0, fontweight="bold", color=AMBER)

    ax2.annotate("Retained Nucleus $V^{(0.90)}$\n$\\{w_1,w_2,w_3\\}$ reaches 94.9%",
                 xy=(2.0, 94.9), xytext=(0.45, 43.0),
                 fontsize=11.5, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=BLUE_TINT, edgecolor=BLUE, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))

    ax2.text(3.56, 62.0, "Truncated Tail\n(Prunes Noise)",
             ha="center", va="center", fontsize=11.6, fontweight="bold", color=OCHRE_RED,
             bbox=dict(boxstyle="round,pad=0.26", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.2))

    style_ax(ax2,
             title=r"Top-$p = 0.90$ Nucleus Truncation ($T=1.0$)",
             xlabel="Candidate Tokens (Descending Probability)",
             ylabel="Probability / Cumulative (%)",
             grid_axis="y",
             title_size=13.8, label_size=12.8, tick_size=12.0)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"$w_{i+1}$" for i in range(5)], fontsize=12.8)
    ax2.set_xlim(-0.56, 4.62)
    ax2.set_ylim(0, 118)
    ax2.legend(loc="center right", bbox_to_anchor=(0.985, 0.22), fontsize=10.5,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig03b_topp_nucleus.png", 1200, 1260)


# ============================================================================
# 7. v2_fig04a_chinchilla_law.png (1200x1260, half)
# ============================================================================
def build_v2_fig04a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.16, right=0.95, top=0.89, bottom=0.14)

    C = np.logspace(18, 25, 300)
    L0_irr = 1.69
    A_coef, alpha_exp = 98.0, 0.083
    L_opt = L0_irr + A_coef * (C ** (-alpha_exp))

    style_ax(ax1,
             title=r"Chinchilla Scaling Law: $L^*(C) = L_0 + A\cdot C^{-\alpha}$",
             xlabel=r"Pretraining Compute Budget $C \approx 6ND$ (FLOPs)",
             ylabel=r"Test Cross-Entropy Loss $L(C)$ (nats/token)",
             title_size=13.6, label_size=12.4, tick_size=11.8)

    ax1.set_xscale("log")
    ax1.set_yscale("log")

    for c_tan in [1e19, 2e20, 4e21, 8e22]:
        c_seg = np.logspace(np.log10(c_tan) - 0.85, np.log10(c_tan) + 1.05, 80)
        l_tan = L0_irr + A_coef * (c_tan ** (-alpha_exp))
        quad_pen = 0.28 * (np.log10(c_seg / c_tan) ** 2)
        ax1.plot(c_seg, l_tan + quad_pen, color="#AABCC9", lw=1.7, linestyle="-", zorder=2)

    ax1.plot([], [], color="#AABCC9", lw=2.0, label="Fixed-model-size trajectories")
    ax1.plot(C, L_opt, color=BLUE, lw=3.2, zorder=4, label=r"Compute-optimal frontier $L^*(C)$")
    ax1.axhline(L0_irr, color=OCHRE_RED, linestyle="--", lw=2.0, zorder=3, label=r"Irreducible entropy floor $L_0 \approx 1.69$")

    ax1.set_xlim(1e18, 1e25)
    ax1.set_ylim(1.50, 6.2)
    ax1.set_yticks([1.7, 2.0, 2.5, 3.0, 4.0, 5.0])
    ax1.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())

    y_at_arrow = L0_irr + A_coef * ((2e23) ** (-alpha_exp))
    ax1.annotate("Diminishing returns toward\nirreducible entropy floor $L_0$",
                 xy=(2e23, y_at_arrow), xytext=(4.5e18, 2.08),
                 fontsize=11.5, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))
    ax1.legend(loc="upper right", fontsize=10.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig04a_chinchilla_law.png", 1200, 1260)


# ============================================================================
# 8. v2_fig04b_gpu_roofline.png (1950x1160, wide)
# ============================================================================
def build_v2_fig04b():
    fig, ax2 = plt.subplots(figsize=(8.125, 4.8333), dpi=240, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.89, bottom=0.15)

    I_vals = np.logspace(-0.3, 3.25, 400)
    peak_tflops = 989.0
    bw_tbs = 3.35
    i_ridge = peak_tflops / bw_tbs
    perf_roof = np.minimum(peak_tflops, bw_tbs * I_vals)

    style_ax(ax2,
             title="GPU Roofline: Prefill Compute vs. Decode Bandwidth",
             xlabel="Arithmetic Intensity $I$ = FLOPs / Memory Bytes (FLOPs/Byte)",
             ylabel="Achievable Compute Throughput (TFLOPS)",
             title_size=13.4, label_size=12.4, tick_size=11.8)

    ax2.set_xscale("log")
    ax2.set_yscale("log")

    mask_mem = I_vals <= i_ridge
    mask_cmp = I_vals >= i_ridge

    ax2.fill_between(I_vals[mask_mem], 1.5, perf_roof[mask_mem], color=OCHRE_RED_TINT, alpha=0.82)
    ax2.fill_between(I_vals[mask_cmp], 1.5, perf_roof[mask_cmp], color=BLUE_TINT, alpha=0.82)
    ax2.plot(I_vals[mask_mem], perf_roof[mask_mem], color=OCHRE_RED, lw=3.4, label="Memory-Bandwidth Wall (Memory-Bound)")
    ax2.plot(I_vals[mask_cmp], perf_roof[mask_cmp], color=BLUE, lw=3.4, label="Peak Compute Ceiling (Compute-Bound)")
    ax2.axvline(i_ridge, color=AMBER, linestyle="--", lw=1.9)
    ax2.text(i_ridge * 0.85, 3.2, f"Ridge Point $I^*\\approx {i_ridge:.0f}$ FLOPs/B",
             ha="right", va="bottom", fontsize=11.8, fontweight="bold", color=AMBER)

    i_dec, p_dec = 2.4, 2.4 * bw_tbs * 0.78
    i_pre, p_pre = 560.0, peak_tflops * 0.82
    ax2.plot(i_dec, p_dec, "o", color=OCHRE_RED, markersize=10.0, markeredgecolor=INK, zorder=6)
    ax2.plot(i_pre, p_pre, "s", color=BLUE, markersize=10.0, markeredgecolor=INK, zorder=6)

    ax2.annotate("Decode (batch = 1, token-by-token)\nStreams active weights + KV cache\n-> Bandwidth sets $t_{\\mathrm{TPOT}}$ floor!",
                 xy=(i_dec, p_dec), xytext=(0.68, 92.0),
                 fontsize=10.8, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))

    ax2.annotate("Prefill (parallel prompt ingestion)\nLarge MatMul -> high intensity\n-> Compute ceiling (sets $t_{\\mathrm{TTFT}}$)",
                 xy=(i_pre, p_pre), xytext=(28.0, 26.0),
                 fontsize=10.8, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))

    ax2.set_xlim(0.5, 1800)
    ax2.set_ylim(2.0, 3200)
    ax2.legend(loc="upper left", fontsize=11.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig04b_gpu_roofline.png", 1950, 1160)


# ============================================================================
# 9. v2_fig05a_rlhf_vs_dpo.png (1950x1200, wide)
# ============================================================================
def build_v2_fig05a():
    W, H = 1950, 1200
    c = HiResCanvas(W, H)

    c.text((64, 32), "Three-Stage RLHF Pipeline vs. Direct Preference Optimization (DPO)",
           font=get_font("bold", 34), fill=INK)

    # Top lane: RLHF
    c.card((64, 108, 1886, 624), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((290, 152), "Route 1: Classic RLHF", font=get_font("bold", 25),
           fill=AMBER, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.text((1852, 152), "High VRAM Cost · 4 Models & Online Sampling",
           font=get_font("bold", 23), fill=MUTED, anchor="rm")

    c.card((92, 214, 520, 380), radius=12, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((306, 256), "1. Supervised Fine-Tuning", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((306, 302), "Curated Q&A demonstrations", font=get_font("reg", 22), fill=INK, anchor="mm")
    c.text((306, 346), "Reference policy pi_ref", font=get_font("mono", 22), fill=MUTED, anchor="mm")

    c.card((592, 214, 1110, 380), radius=12, fill=BG_PAPER, outline=AMBER, width=2.0)
    c.text((851, 256), "2. Explicit Reward Model", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.text((851, 302), "Human pairwise ranking (y_w > y_l)", font=get_font("reg", 22), fill=INK, anchor="mm")
    c.text((851, 346), "Fits scalar scorer r_phi(x,y)", font=get_font("mono", 22), fill=MUTED, anchor="mm")

    c.card((1182, 214, 1854, 380), radius=12, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((1518, 256), "3. Online PPO Optimization", font=get_font("bold", 24), fill=OCHRE_RED, anchor="mm")
    c.text((1518, 302), "Rollout -> RM Score -> KL Constraint", font=get_font("reg", 22), fill=INK, anchor="mm")
    c.text((1518, 346), "max E[r_phi] - beta*D_KL(pi_theta || pi_ref)", font=get_font("mono", 21), fill=OCHRE_RED, anchor="mm")

    c.arrow((522, 297), (588, 297), fill=AMBER, width=3.6)
    c.arrow((1112, 297), (1178, 297), fill=OCHRE_RED, width=3.6)

    c.card((92, 410, 1854, 596), radius=12, fill=BG_PAPER, outline=BORDER, width=1.6)
    c.multiline(122, 434,
                "- Memory overhead: PPO keeps four large models resident simultaneously (policy, value, reference, reward), making tuning brittle.\n"
                "- Reward hacking: If the reward model favors verbosity or flattery, online exploration exploits and amplifies that bias.",
                get_font("reg", 23), 1700, fill=INK, line_gap=12)

    # Bottom lane: DPO
    c.card((64, 656, 1886, 1162), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.pill((310, 700), "Route 2: DPO (Direct Alignment)", font=get_font("bold", 25),
           fill=BLUE, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.text((1852, 700), "No Separate RM or PPO · Closed-Form Ratio",
           font=get_font("bold", 23), fill=BLUE, anchor="rm")

    c.card((92, 762, 540, 932), radius=12, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((316, 804), "pi_ref + Static Pairs", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((316, 850), "Offline preference dataset", font=get_font("reg", 22), fill=INK, anchor="mm")
    c.text((316, 894), "(x, y_win, y_lose)", font=get_font("mono", 22), fill=MUTED, anchor="mm")

    c.card((614, 762, 1420, 932), radius=12, fill=BG_PAPER, outline=BLUE, width=2.2)
    c.text((1017, 804), "DPO Closed-Form Loss (No Reward Model Needed!)", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((1017, 850), "Raises log-ratio on y_win, lowers log-ratio on y_lose", font=get_font("reg", 22), fill=INK, anchor="mm")
    c.text((1017, 894), "-log sigma(beta*log(pi/pi_ref)(y_w) - beta*log(pi/pi_ref)(y_l))",
           font=get_font("mono", 21), fill=BLUE_DEEP, anchor="mm")

    c.card((1494, 762, 1854, 932), radius=12, fill=BLUE, outline=BLUE_DEEP, width=2.0)
    c.text((1674, 822), "Aligned Policy", font=get_font("bold", 25), fill=INK_ON_DARK, anchor="mm")
    c.text((1674, 872), "pi_theta (Stable Convergence)", font=get_font("monobold", 21), fill="#DCECF6", anchor="mm")

    c.arrow((542, 847), (610, 847), fill=BLUE, width=3.6)
    c.arrow((1422, 847), (1490, 847), fill=BLUE, width=3.6)

    c.card((92, 962, 1854, 1134), radius=12, fill=BG_PAPER, outline=BLUE_MID, width=1.6)
    c.multiline(122, 986,
                "- Key insight: Mapping optimal KL-regularized policy directly to implicit reward turns RL into simple supervised binary cross-entropy.\n"
                "- Shared blind spot: Whether RLHF or DPO, if human raters reward flattery over truth, sycophancy bias (r) gets baked into weights.",
                get_font("reg", 23), 1700, fill=INK, line_gap=12)

    return c.save("v2_fig05a_rlhf_vs_dpo.png")


# ============================================================================
# 10. v2_fig05b_sycophancy_phase.png (1200x1240, half)
# ============================================================================
def build_v2_fig05b():
    fig, ax = plt.subplots(figsize=(5.4545, 5.6363), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.17, right=0.95, top=0.89, bottom=0.14)

    dq = np.linspace(0, 5.0, 200)
    r_line = dq

    ax.fill_between(dq, r_line, 5.0, color=OCHRE_RED_TINT, alpha=0.92)
    ax.fill_between(dq, 0.0, r_line, color=BLUE_TINT, alpha=0.92)
    ax.plot(dq, r_line, color=INK, lw=2.8, linestyle="--")
    ax.text(2.58, 2.58, r"Boundary $r = \Delta_Q$",
            fontsize=11.6, fontweight="bold", color=INK, ha="center", va="center", rotation=45,
            bbox=dict(boxstyle="round,pad=0.18", facecolor=BG_PAPER, edgecolor=INK, lw=1.0), zorder=5)

    ax.plot(1.15, 3.25, "o", color=OCHRE_RED, markersize=10.0, markeredgecolor=INK, zorder=6)
    ax.annotate("Case A: Echoes wrong user hint\n($\\Delta_Q=1.15,\\;r=3.25$)\n$\\Rightarrow$ Sycophancy wins",
                xy=(1.15, 3.25), xytext=(0.15, 3.92),
                fontsize=12.0, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.4),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.7))

    ax.plot(3.85, 0.95, "s", color=BLUE, markersize=10.0, markeredgecolor=INK, zorder=6)
    ax.annotate("Case B: Flags math error\n($\\Delta_Q=3.85,\\;r=0.95$)\n$\\Rightarrow$ Truth wins",
                xy=(3.85, 0.95), xytext=(1.68, 0.16),
                fontsize=12.0, fontweight="bold", color=BLUE_DEEP,
                bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.4),
                arrowprops=dict(arrowstyle="->", color=BLUE_DEEP, lw=1.7))

    ax.text(1.05, 2.35, "Sycophancy Zone\n$r > \\Delta_Q$",
            fontsize=12.4, fontweight="bold", color=OCHRE_RED, ha="center", va="center")
    ax.text(3.85, 2.25, "Truthful Zone\n$r < \\Delta_Q$",
            fontsize=12.4, fontweight="bold", color=BLUE_DEEP, ha="center", va="center")

    style_ax(ax,
             title="Theorem 5.1: Sycophancy Phase Diagram",
             xlabel=r"Truth Quality Gap $\Delta_Q = Q(y_{\mathrm{true}})-Q(y_{\mathrm{syco}})$",
             ylabel=r"Sycophancy Bonus $r$",
             title_size=13.8, label_size=12.8, tick_size=12.2)
    ax.set_xlim(0, 5.0)
    ax.set_ylim(0, 5.0)

    return save_mpl_exact(fig, "v2_fig05b_sycophancy_phase.png", 1200, 1240)


# ============================================================================
# 11. v2_fig06a_passk_curves.png (1200x1260, half)
# ============================================================================
def build_v2_fig06a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    k = np.arange(1, 17)
    specs_p = [
        (0.60, BLUE,     "-s", r"Single-try $p = 0.60$ (Easy)"),
        (0.35, BLUE_MID, "-o", r"Single-try $p = 0.35$ (Medium)"),
        (0.15, AMBER,    "-^", r"Single-try $p = 0.15$ (Hard)"),
    ]

    style_ax(ax1,
             title=r"Verified Sampling: $\mathrm{Pass}@k = 1 - (1-p)^k$",
             xlabel=r"Independent Parallel Samples $k$ (1 to 16)",
             ylabel=r"Probability of $\geq 1$ Correct Solution",
             title_size=13.8, label_size=12.8, tick_size=12.0)

    for pv, col, mk, lbl in specs_p:
        pk = 1.0 - (1.0 - pv) ** k
        ax1.plot(k, pk, mk, color=col, lw=2.7, markersize=6.4, label=lbl)

    val_16 = 1.0 - (1.0 - 0.15) ** 16
    ax1.annotate(f"At $k=16$: {val_16*100:.1f}%\n(>6x single-try rate)",
                 xy=(16, val_16), xytext=(7.8, 0.54),
                 fontsize=11.6, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.6))

    ax1.text(8.5, 0.08, "Requirement: reliable verifier (tests/checker)\nto pick the passing draft from $k$ candidates",
             fontsize=11.0, color=INK, ha="center",
             bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=BORDER, lw=1.1))

    ax1.set_xticks([1, 2, 4, 6, 8, 10, 12, 14, 16])
    ax1.set_xlim(0.4, 16.7)
    ax1.set_ylim(0, 1.08)
    ax1.legend(loc="lower right", bbox_to_anchor=(0.99, 0.21), fontsize=10.8,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig06a_passk_curves.png", 1200, 1260)


# ============================================================================
# 12. v2_fig06b_majority_cubic.png (1200x1260, half)
# ============================================================================
def build_v2_fig06b():
    fig, ax2 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    p = np.linspace(0, 1, 400)
    p_maj = (p ** 2) * (3.0 - 2.0 * p)

    style_ax(ax2,
             title=r"Theorem 6.2: 3-Model Majority $P_{\mathrm{maj}}(p)=3p^2-2p^3$",
             xlabel=r"Single-Model Accuracy $p \in [0, 1]$",
             ylabel=r"Majority-Vote Accuracy $P_{\mathrm{maj}}(p)$",
             title_size=13.5, label_size=12.8, tick_size=12.0)

    mask_bad  = p <= 0.5
    mask_good = p >= 0.5
    ax2.fill_between(p[mask_bad],  p_maj[mask_bad],  p[mask_bad],  color=OCHRE_RED_TINT, alpha=0.92,
                     label=r"Degradation ($p<0.5 \Rightarrow P_{\mathrm{maj}}<p$)")
    ax2.fill_between(p[mask_good], p[mask_good], p_maj[mask_good], color=BLUE_TINT,  alpha=0.92,
                     label=r"Amplification ($p>0.5 \Rightarrow P_{\mathrm{maj}}>p$)")

    ax2.plot(p, p, "--", color=MUTED, lw=2.2, label=r"Baseline $y = p$")
    ax2.plot(p, p_maj, "-", color=BLUE, lw=3.2, label=r"Majority vote $3p^2-2p^3$")

    for px_i, py_i in [(0.0, 0.0), (0.5, 0.5), (1.0, 1.0)]:
        ax2.plot(px_i, py_i, "o", color=OCHRE_RED if px_i == 0.5 else INK,
                 markersize=9.0 if px_i == 0.5 else 6.0, zorder=6)

    ax2.axvline(0.5, color=OCHRE_RED, linestyle=":", lw=1.8)
    ax2.annotate("Threshold $(0.5, 0.5)$\nBelow 50%, voting hurts!",
                 xy=(0.5, 0.5), xytext=(0.03, 0.62),
                 fontsize=11.5, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))

    ax2.annotate("Trap ($P_{\\mathrm{maj}} < p$)",
                 xy=(0.25, 0.19), xytext=(0.54, 0.05),
                 fontsize=11.5, fontweight="bold", color=OCHRE_RED,
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))
    ax2.annotate("Gain ($P_{\\mathrm{maj}} > p$)",
                 xy=(0.75, 0.81), xytext=(0.04, 0.90),
                 fontsize=11.5, fontweight="bold", color=BLUE,
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))

    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 1.06)
    ax2.legend(loc="lower right", bbox_to_anchor=(0.985, 0.16), fontsize=9.8,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig06b_majority_cubic.png", 1200, 1260)


# ============================================================================
# 13. v2_fig07a_vit_patch_pool.png (1200x1320, half)
# ============================================================================
def build_v2_fig07a():
    W, H = 1200, 1320
    c = HiResCanvas(W, H)

    c.text((600, 48), "2x2 Patch Swap Counterexample (No Positional Encoding)",
           font=get_font("bold", 35), fill=INK, anchor="mm")

    def draw_patch_grid(gx, gy, label_top, patches_2x2):
        c.text((gx + 198, gy - 36), label_top, font=get_font("bold", 28), fill=INK, anchor="mm")
        c.card((gx - 8, gy - 8, gx + 404, gy + 324), radius=14, fill=BG_PAPER, outline=INK, width=2.4)
        for r in range(2):
            for col in range(2):
                px0 = gx + col * 206
                py0 = gy + r * 166
                p_name, p_vec, p_bg, p_fg = patches_2x2[r][col]
                c.card((px0, py0, px0 + 190, py0 + 150), radius=10, fill=p_bg, outline=p_fg, width=2.0)
                c.text((px0 + 95, py0 + 48), p_name, font=get_font("bold", 28), fill=p_fg, anchor="mm")
                c.text((px0 + 95, py0 + 106), p_vec, font=get_font("monobold", 25), fill=INK, anchor="mm")

    sky_p   = ("Sky",   "f1=[.9,.1]", BLUE_TINT, BLUE_DEEP)
    bird_p  = ("Bird",  "f2=[.7,.3]", AMBER_TINT, AMBER_DEEP)
    grass_p = ("Grass", "f3=[.1,.8]", "#EFECE3", INK)
    water_p = ("Water", "f4=[.3,.8]", "#E1ECF3", BLUE_DEEP)

    draw_patch_grid(92, 146, "Original I_A (Normal)", [[sky_p, bird_p], [grass_p, water_p]])
    draw_patch_grid(712, 146, "Swapped I_B (Rows Swapped)", [[grass_p, water_p], [sky_p, bird_p]])

    c.arrow((290, 472), (430, 554), fill=BLUE, width=3.8)
    c.arrow((910, 472), (770, 554), fill=AMBER, width=3.8)

    c.card((76, 560, 1124, 872), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.4)
    c.text((600, 606), "Position-Free Features + Average Pooling",
           font=get_font("bold", 30), fill=OCHRE_RED, anchor="mm")
    c.text((600, 658), "f(x_k) sees only local patch content; sum erases order!",
           font=get_font("reg", 27), fill=INK, anchor="mm")
    c.line([(114, 696), (1086, 696)], fill=OCHRE_RED, width=1.8)
    c.text((600, 746), "z_avg(I_A) = z_avg(I_B) = (f1+f2+f3+f4)/4 = [0.50, 0.50]",
           font=get_font("monobold", 26), fill=OCHRE_RED, anchor="mm")
    c.text((600, 812), "Identical output -> model cannot tell top from bottom".replace("->", "\u2192"),
           font=get_font("bold", 27), fill=INK, anchor="mm")

    c.arrow((600, 874), (600, 942), fill=BLUE, width=3.8)

    c.card((76, 948, 1124, 1272), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.4)
    c.pill((600, 1002), "Fix: Inject 2D Positional Encoding p_(r,c)",
           font=get_font("bold", 28), fill=BLUE_DEEP, text_fill=INK_ON_DARK, pad_x=24, pad_y=7)
    c.multiline(112, 1058,
                "Update input to x'_(r,c) = x_(r,c) + p_(r,c) (or apply 2D-RoPE).\n"
                "Now \"sky in row 1\" f(x_sky + p_11) and \"sky in row 2\" f(x_sky + p_21) map to distinct vectors, preserving spatial layout.",
                get_font("reg", 27), 976, fill=INK, line_gap=10)

    return c.save("v2_fig07a_vit_patch_pool.png")


# ============================================================================
# 14. v2_fig07b_dit_dual_stream.png (1950x1200, wide)
# ============================================================================
def build_v2_fig07b():
    W, H = 1950, 1200
    c = HiResCanvas(W, H)

    c.text((64, 30), "Diffusion Noise Schedule & Joint Audio-Video Dual-Stream DiT",
           font=get_font("bold", 34), fill=INK)

    c.card((64, 96, 1886, 488), radius=16, fill=BG_WARM, outline=BORDER, width=1.8)
    fig, ax = plt.subplots(figsize=(8.85, 1.82), dpi=200, facecolor=BG_WARM)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.14)
    ax.set_facecolor(BG_WARM)

    xv = np.linspace(-3.5, 3.5, 240)
    d0 = 0.58 * np.exp(-((xv + 1.25) / 0.42) ** 2) + 0.72 * np.exp(-((xv - 1.15) / 0.36) ** 2)
    dt_m = 0.46 * np.exp(-((xv + 0.65) / 0.85) ** 2) + 0.50 * np.exp(-((xv - 0.60) / 0.82) ** 2)
    dT = 0.68 * np.exp(-(xv / 1.15) ** 2)

    offsets = [(0.0, d0, BLUE, r"Clean Manifold $x_0 \sim p_{\mathrm{data}}$"),
               (9.4, dt_m, AMBER, r"Noisy Latent $x_t$"),
               (18.8, dT, MUTED, r"Gaussian Noise $x_T \sim \mathcal{N}(0, I)$")]

    for x_off, dens, col, title_s in offsets:
        ax.fill_between(xv + x_off, 0, dens, color=col, alpha=0.24)
        ax.plot(xv + x_off, dens, color=col, lw=2.6)
        ax.text(x_off, 0.90, title_s, ha="center", va="bottom",
                fontsize=12.8, fontweight="bold", color=col)

    ax.annotate("", xy=(5.7, 0.64), xytext=(3.5, 0.64),
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.8, ls="--"))
    ax.text(4.6, 0.73, "Forward noise $q$", ha="center", fontsize=12.0, color=MUTED)
    ax.annotate("", xy=(3.5, 0.28), xytext=(5.7, 0.28),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.2))
    ax.text(4.6, 0.08, "DiT denoise $p_\\theta$", ha="center", fontsize=12.0, fontweight="bold", color=OCHRE_RED)

    ax.annotate("", xy=(15.1, 0.64), xytext=(12.9, 0.64),
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.8, ls="--"))
    ax.text(14.0, 0.73, "Add noise", ha="center", fontsize=12.0, color=MUTED)
    ax.annotate("", xy=(12.9, 0.28), xytext=(15.1, 0.28),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.2))
    ax.text(14.0, 0.08, "Start sampling", ha="center", fontsize=12.0, fontweight="bold", color=OCHRE_RED)

    ax.set_xlim(-4.3, 24.0)
    ax.set_ylim(0, 1.22)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    c.paste_mpl(fig, pos=(90, 110), dpi=200)

    c.card((64, 520, 1886, 1152), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.text((975, 566), "Joint Audio-Video Diffusion Transformer (Joint MM-DiT Block)",
           font=get_font("bold", 28), fill=BLUE_DEEP, anchor="mm")

    c.card((96, 626, 540, 824), radius=14, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((318, 676), "Video Patches Z_t^(V)", font=get_font("bold", 25), fill=BLUE, anchor="mm")
    c.text((318, 728), "+ 3D Spatiotemporal PE", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((318, 776), "(frame t, row r, col c)", font=get_font("mono", 22), fill=MUTED, anchor="mm")

    c.card((96, 868, 540, 1066), radius=14, fill=BG_PAPER, outline=AMBER, width=2.0)
    c.text((318, 918), "Audio Latents Z_t^(A)", font=get_font("bold", 25), fill=AMBER, anchor="mm")
    c.text((318, 970), "+ 1D Time-Sync PE", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((318, 1018), "(shared timestamp t)", font=get_font("mono", 22), fill=MUTED, anchor="mm")

    c.card((624, 614, 1420, 1116), radius=14, fill=BG_PAPER, outline=BLUE_DEEP, width=2.2)
    c.text((1022, 654), "Concatenated Joint Attention Matrix", font=get_font("bold", 25), fill=BLUE_DEEP, anchor="mm")

    quads = [
        (652, 694, 1006, 886, "V <-> V", "Visual motion &\nspatial coherence", BLUE_TINT, BLUE),
        (1038, 694, 1392, 886, "V <- A", "Audio drives visuals\n(beats -> lip sync)", OCHRE_RED_TINT, OCHRE_RED),
        (652, 906, 1006, 1098, "A <- V", "Visuals cue foley\n(impact -> timbre)", OCHRE_RED_TINT, OCHRE_RED),
        (1038, 906, 1392, 1098, "A <-> A", "Acoustic melody,\nprosody & room tone", AMBER_TINT, AMBER),
    ]
    for qx0, qy0, qx1, qy1, qt, qd, qbg, qcol in quads:
        c.card((qx0, qy0, qx1, qy1), radius=12, fill=qbg, outline=qcol, width=1.9)
        c.text(((qx0 + qx1) / 2, qy0 + 42), qt, font=get_font("monobold", 26), fill=qcol, anchor="mm")
        c.text(((qx0 + qx1) / 2, qy0 + 124), qd, font=get_font("reg", 22), fill=INK, anchor="mm")

    c.arrow((542, 725), (620, 774), fill=BLUE, width=3.6)
    c.arrow((542, 967), (620, 994), fill=AMBER, width=3.6)

    c.card((1496, 694, 1854, 1018), radius=14, fill=BG_PAPER, outline=BLUE, width=2.2)
    c.text((1675, 760), "Joint Predicted Noise", font=get_font("bold", 25), fill=BLUE, anchor="mm")
    c.text((1675, 818), "eps_theta^(V), eps_theta^(A)", font=get_font("monobold", 22), fill=INK, anchor="mm")
    c.line([(1528, 862), (1822, 862)], fill=BLUE_MID, width=1.8)
    c.text((1675, 934), "Native frame-level\naudio-video sync", font=get_font("bold", 24), fill=BLUE_DEEP, anchor="mm")
    c.arrow((1422, 856), (1492, 856), fill=BLUE, width=3.6)

    return c.save("v2_fig07b_dit_dual_stream.png")


# ============================================================================
# 15. v2_fig08a_min_priv_venn.png (1200x1200, half)
# ============================================================================
def build_v2_fig08a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.4545), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.04, right=0.96, top=0.89, bottom=0.06)

    ax1.set_facecolor(BG_PAPER)
    ax1.set_aspect("equal")
    ax1.set_title(r"Least-Privilege Intersection $E_i = P \cap R_i$", fontsize=14.6, fontweight="bold", pad=12, color=INK)

    c_left  = Circle((-0.62, 0.05), 1.12, facecolor=BLUE_TINT, edgecolor=BLUE, lw=2.4, alpha=0.88)
    c_right = Circle((0.62, 0.05),  1.12, facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=2.4, alpha=0.84)
    ax1.add_patch(c_left)
    ax1.add_patch(c_right)

    yy = np.linspace(-0.93, 0.93, 240)
    x_r_bound = -0.62 + np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    x_l_bound =  0.62 - np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    ax1.fill_betweenx(yy + 0.05, x_l_bound, x_r_bound, color=BLUE, alpha=0.94, zorder=4)

    ax1.text(-1.14, 0.16, "Task Policy $P$\n(read-only)", ha="center", va="center",
             fontsize=12.4, fontweight="bold", color=BLUE, zorder=5)
    ax1.text(1.14, 0.16, "Requested $R_i$\n(incl. high-risk)", ha="center", va="center",
             fontsize=12.4, fontweight="bold", color=OCHRE_RED, zorder=5)
    ax1.text(0.0, 0.06, "Granted\n$E_i=P\\cap R_i$", ha="center", va="center",
             fontsize=12.0, fontweight="bold", color=INK_ON_DARK, zorder=6)

    ax1.text(0.0, -1.36, r"Strips excess surface $R_i \setminus P$ at the gateway",
             ha="center", va="center", fontsize=12.4, fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.30", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2))

    ax1.set_xlim(-1.90, 1.90)
    ax1.set_ylim(-1.66, 1.36)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_visible(False)

    return save_mpl_exact(fig, "v2_fig08a_min_priv_venn.png", 1200, 1200)


# ============================================================================
# 16. v2_fig08b_watermark_ztest.png (1200x1260, half)
# ============================================================================
def build_v2_fig08b():
    fig, ax2 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    n_tok = 200
    p0 = 0.50
    sigma = math.sqrt(p0 * (1.0 - p0) / n_tok)
    p_grid = np.linspace(0.34, 0.84, 400)
    pdf_null = (1.0 / (sigma * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((p_grid - p0) / sigma) ** 2)
    p_crit = p0 + 3.0 * sigma
    p_obs = 0.715

    style_ax(ax2,
             title=r"Green-List Watermark Test ($p_0=0.5$, $n=200$)",
             xlabel=r"Green-Token Fraction $\hat{p} = G / n$",
             ylabel="Null Density",
             grid_axis="x",
             title_size=13.8, label_size=12.8, tick_size=12.0)

    ax2.plot(p_grid, pdf_null, color=BLUE, lw=2.8, label=r"Human text $H_0:\mathcal{N}(0.5,\sigma^2)$")
    ax2.fill_between(p_grid[p_grid <= p_crit], 0, pdf_null[p_grid <= p_crit], color=BLUE_TINT, alpha=0.80)
    ax2.fill_between(p_grid[p_grid >= p_crit], 0, pdf_null[p_grid >= p_crit], color=OCHRE_RED, alpha=0.82,
                     label=r"Rejection tail ($z > 3.0$)")

    ax2.axvline(p0, color=MUTED, linestyle=":", lw=1.6)
    ax2.axvline(p_crit, color=OCHRE_RED, linestyle="--", lw=2.0)
    ax2.text(p_crit - 0.012, 8.2, f"Cutoff\n${p_crit:.2f}$",
             fontsize=11.5, fontweight="bold", color=OCHRE_RED, ha="right")

    ax2.axvline(p_obs, color=AMBER, linestyle="-", lw=2.8)
    ax2.plot(p_obs, 0.5, "^", color=AMBER, markersize=9.5, zorder=6)
    ax2.annotate("Observed $\\hat{p}=0.72$\n($z=6.1$, watermarked!)",
                 xy=(p_obs, 3.0), xytext=(0.74, 6.2),
                 fontsize=10.2, fontweight="bold", color=AMBER_DEEP, ha="center",
                 bbox=dict(boxstyle="round,pad=0.22", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.5))

    ax2.set_xlim(0.34, 0.94)
    ax2.set_ylim(0, 14.2)
    ax2.legend(loc="upper left", fontsize=11.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig08b_watermark_ztest.png", 1200, 1260)


# ============================================================================
# 17. v2_fig08c_collab_feasible.png (1200x1260, half)
# ============================================================================
def build_v2_fig08c():
    fig, ax3 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    modes = ["Human\nBaseline $h$", "Effective Collab\n($g+v < h$)", "Negative ROI\n($g+v > h$)"]
    xm = np.arange(3)
    bw = 0.56

    style_ax(ax3,
             title=r"Theorem 8.3: Net Time-Saving ($g + v < h$)",
             xlabel="Workflow Comparison",
             ylabel="Total Task Time Breakdown (min)",
             grid_axis="y",
             title_size=12.8, label_size=12.4, tick_size=11.6)

    ax3.bar(0, 60, width=bw, color=BLUE, edgecolor=INK, lw=1.1, label="Human baseline $h$")
    ax3.text(0, 30, "$h = 60$\nmin", ha="center", va="center",
             fontsize=12.5, fontweight="bold", color=INK_ON_DARK)

    ax3.bar(1, 12, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.1, label="Prompt + gen $g$")
    ax3.bar(1, 18, bottom=12, width=bw, color=BLUE_MID, edgecolor=INK, lw=1.1, label="Verify time $v$")
    ax3.bar(1, 30, bottom=30, width=bw, facecolor="none", edgecolor=BLUE, lw=1.8, linestyle="--", zorder=3)
    ax3.text(1, 6, "$g=12$", ha="center", va="center", fontsize=11.8, fontweight="bold", color=INK_ON_DARK)
    ax3.text(1, 21, "$v=18$", ha="center", va="center", fontsize=11.8, fontweight="bold", color=INK_ON_DARK)
    ax3.text(1, 45, "Net Save\n30 min", ha="center", va="center", fontsize=11.8, fontweight="bold", color=BLUE, zorder=6,
             bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_PAPER, edgecolor="none", alpha=0.96))

    ax3.bar(2, 22, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.1)
    ax3.bar(2, 50, bottom=22, width=bw, color=OCHRE_RED, edgecolor=INK, lw=1.1, label="Rework $v'$")
    ax3.text(2, 11, "$g=22$", ha="center", va="center", fontsize=11.8, fontweight="bold", color=INK_ON_DARK)
    ax3.text(2, 47, "Rework\n50 min", ha="center", va="center", fontsize=11.8, fontweight="bold", color=INK_ON_DARK)
    ax3.text(2, 74.5, "72m > h (Loss!)", ha="center", va="bottom",
             fontsize=11.8, fontweight="bold", color=OCHRE_RED)

    ax3.axhline(60, color=BLUE, linestyle="--", lw=1.8)
    ax3.set_xticks(xm)
    ax3.set_xticklabels(modes, fontsize=11.5, fontweight="bold")
    ax3.set_xlim(-0.56, 2.62)
    ax3.set_ylim(0, 98)
    ax3.legend(loc="upper left", fontsize=10.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig08c_collab_feasible.png", 1200, 1260)


ALL_SPLIT_BUILDERS = [
    build_v2_fig01a,
    build_v2_fig01b,
    build_v2_fig02a,
    build_v2_fig02b,
    build_v2_fig03a,
    build_v2_fig03b,
    build_v2_fig04a,
    build_v2_fig04b,
    build_v2_fig05a,
    build_v2_fig05b,
    build_v2_fig06a,
    build_v2_fig06b,
    build_v2_fig07a,
    build_v2_fig07b,
    build_v2_fig08a,
    build_v2_fig08b,
    build_v2_fig08c,
]


def main():
    print(f"Generating {len(ALL_SPLIT_BUILDERS)} English Vol 2 split diagrams in {OUT_DIR_EN}...")
    for idx, fn in enumerate(ALL_SPLIT_BUILDERS, 1):
        p = fn()
        with Image.open(p) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (0, 0))
            kb = p.stat().st_size / 1024.0
        print(f"[{idx:02d}/{len(ALL_SPLIT_BUILDERS):02d}] {p.name:<34s} | {w:4d}x{h:<4d} px | DPI={dpi[0]:.0f} | {kb:6.1f} KB")


if __name__ == "__main__":
    main()
