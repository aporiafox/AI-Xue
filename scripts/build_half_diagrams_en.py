# -*- coding: utf-8 -*-
"""
AI-Xue (Volume 2, English Edition): 9 Vertical 4:5 Half-Column Diagrams
- 6 native mathematical plots (n_v2_*)
- 3 structured policy/architecture diagrams (c_v2_ch05 / c_v2_ch08)
Specs: 1200 x 1500 px (4:5 vertical, 300 DPI) on warm paper #FFFDF9, Rational Blue #2C6485 palette.
"""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Circle
import numpy as np
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "diagrams_en"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG_PAPER   = "#FFFDF9"
INK        = "#23211F"
MUTED      = "#5F5850"
SPINE      = "#968D80"
GRID       = "#E6DFD2"

BLUE       = "#2C6485"
BLUE_MID   = "#5B8FA8"
BLUE_TINT  = "#EEF4F8"
BLUE_BDR   = "#A7C2D4"

AMBER      = "#8C5E22"
AMBER_MID  = "#C88E3B"
AMBER_TINT = "#F8F2E4"

RED        = "#B84A39"
RED_TINT   = "#FAF0EE"

GREEN      = "#3A7D5C"
GREEN_TINT = "#EBF5EF"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Microsoft YaHei", "SimHei"],
    "axes.unicode_minus": False,
    "mathtext.fontset": "stix",
    "figure.facecolor": BG_PAPER,
    "savefig.facecolor": BG_PAPER,
    "axes.facecolor": BG_PAPER,
    "axes.edgecolor": SPINE,
    "axes.linewidth": 1.15,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "grid.color": GRID,
    "grid.linestyle": "--",
    "grid.linewidth": 0.85,
})


def style_ax(ax, title=None, xlabel=None, ylabel=None, grid_axis="both",
             title_size=12.8, label_size=12.0, tick_size=11.0):
    ax.set_facecolor(BG_PAPER)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SPINE)
    ax.spines["bottom"].set_color(SPINE)
    ax.spines["left"].set_linewidth(1.15)
    ax.spines["bottom"].set_linewidth(1.15)
    if grid_axis:
        ax.grid(True, axis=grid_axis, color=GRID, linestyle="--", linewidth=0.85, alpha=0.85)
        ax.set_axisbelow(True)
    else:
        ax.grid(False)
    if title:
        ax.set_title(title, fontsize=title_size, fontweight="bold", color=INK, pad=6)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=label_size, color=INK, labelpad=5)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=label_size, color=INK, labelpad=5)
    ax.tick_params(labelsize=tick_size, length=4, width=1.0, color=SPINE)


def save_exact(fig, filename):
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER)
    plt.close(fig)
    with Image.open(out_path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (1200, 1500):
            rgb = rgb.resize((1200, 1500), Image.Resampling.LANCZOS)
        rgb.save(out_path, format="PNG", dpi=(300, 300))
    print(f"[OK] {out_path.name} -> 1200x1500 px")


# ============================================================================
# 1. n_v2_ch01_highdim_ortho.png
# ============================================================================
def build_ch01_highdim_ortho():
    fig, axes = plt.subplots(
        3, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER, sharex=True
    )
    fig.subplots_adjust(left=0.17, right=0.95, top=0.95, bottom=0.13, hspace=0.34)

    x = np.linspace(-0.9995, 0.9995, 1600)

    def dot_pdf(d, xv):
        log_c = math.lgamma(d / 2.0) - 0.5 * math.log(math.pi) - math.lgamma((d - 1.0) / 2.0)
        log_f = log_c + ((d - 3.0) / 2.0) * np.log(np.maximum(1.0 - xv ** 2, 1e-300))
        return np.exp(log_f)

    configs = [
        {
            "d": 3,
            "color": AMBER,
            "tint": AMBER_TINT,
            "ylim": (0, 0.85),
            "yticks": [0, 0.5],
            "title": r"$d = 3$ (Uniform Spread)",
            "sigma_txt": r"$\sigma = 1/\sqrt{3} \approx 0.577$",
            "note_xy": (0.48, 0.63),
        },
        {
            "d": 64,
            "color": GREEN,
            "tint": GREEN_TINT,
            "ylim": (0, 4.1),
            "yticks": [0, 2, 4],
            "title": r"$d = 64$ (Concentrating Near 0)",
            "sigma_txt": r"$\sigma = 1/\sqrt{64} = 0.125$",
            "note_xy": (0.58, 2.75),
        },
        {
            "d": 4096,
            "color": BLUE,
            "tint": BLUE_TINT,
            "ylim": (0, 31.0),
            "yticks": [0, 15, 30],
            "title": r"$d = 4096$ (Near-Orthogonal Spike)",
            "sigma_txt": r"$\sigma = 1/64 \approx 0.0156$",
            "note_xy": (0.56, 20.5),
        },
    ]

    for idx, (ax, cfg) in enumerate(zip(axes, configs)):
        d = cfg["d"]
        sigma = 1.0 / math.sqrt(d)
        y = dot_pdf(d, x)

        style_ax(
            ax,
            title=cfg["title"],
            ylabel="Density" if idx == 1 else None,
            grid_axis="y",
            title_size=12.2,
            label_size=12.0,
            tick_size=10.5,
        )
        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(*cfg["ylim"])
        ax.set_yticks(cfg["yticks"])

        ax.axvline(0.0, color=RED, linestyle=":", linewidth=1.15, alpha=0.85, zorder=2)

        ax.plot(x, y, color=cfg["color"], linewidth=2.2, zorder=4)
        mask_sig = np.abs(x) <= sigma
        ax.fill_between(x, 0, y, color=cfg["tint"], alpha=0.75, zorder=2)
        ax.fill_between(x[mask_sig], 0, y[mask_sig], color=cfg["color"], alpha=0.22, zorder=3)

        ax.text(
            cfg["note_xy"][0], cfg["note_xy"][1], cfg["sigma_txt"],
            fontsize=10.8, fontweight="bold", color=cfg["color"],
            ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", facecolor=BG_PAPER, edgecolor="none", alpha=0.9),
            zorder=5,
        )

        if d == 3:
            ax.plot([-1, -1], [0, 0.5], color=AMBER, linewidth=1.6, linestyle="--", zorder=3)
            ax.plot([1, 1], [0, 0.5], color=AMBER, linewidth=1.6, linestyle="--", zorder=3)
            ax.text(-0.56, 0.63, r"$\pm\sigma$ band", fontsize=10.5, color=MUTED, ha="center", va="center")
        elif d == 4096:
            ax.annotate(
                r"$\theta \approx 90^\circ$",
                xy=(0.0, 25.5), xytext=(-0.52, 23.0),
                fontsize=11.0, fontweight="bold", color=RED, ha="center", va="center",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2, shrinkA=2, shrinkB=4),
                zorder=5,
            )

    axes[-1].set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    axes[-1].set_xticklabels(["-1", "-0.5", "0", "0.5", "1"], fontsize=11.0)
    axes[-1].set_xlabel(r"Random Unit Dot Product $u \cdot v = \cos\theta$", fontsize=11.8, labelpad=6, color=INK)

    save_exact(fig, "n_v2_ch01_highdim_ortho.png")


# ============================================================================
# 2. n_v2_ch02_quad_vs_kv.png
# ============================================================================
def build_ch02_quad_vs_kv():
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER, sharex=True
    )
    fig.subplots_adjust(left=0.20, right=0.95, top=0.94, bottom=0.12, hspace=0.32)

    L = np.linspace(0, 100, 250)

    flops_rel = (L / 10.0) ** 2
    lin_ref = L / 10.0

    style_ax(
        ax1,
        title=r"(a) Prefill Attention Compute $O(L^2)$",
        ylabel="Relative FLOPs",
        grid_axis="both",
        title_size=12.4,
        label_size=11.8,
        tick_size=10.5,
    )
    ax1.plot(L, lin_ref, color=AMBER, linestyle="--", linewidth=1.6, label=r"Linear ref $O(L)$", zorder=3)
    ax1.plot(L, flops_rel, color=BLUE, linewidth=2.5, label=r"Attention $O(L^2)$", zorder=4)
    ax1.fill_between(L, 0, flops_rel, color=BLUE_TINT, alpha=0.85, zorder=2)

    ax1.scatter([10, 100], [1, 100], color=RED, s=34, zorder=5)
    ax1.annotate(
        "10K -> 100K:\n10x len, 100x FLOPs",
        xy=(91, 83), xytext=(42, 54),
        fontsize=10.5, fontweight="bold", color=RED, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax1.set_xlim(0, 105)
    ax1.set_ylim(0, 118)
    ax1.set_yticks([0, 25, 50, 75, 100])
    ax1.set_yticklabels(["0", "25x", "50x", "75x", "100x"], fontsize=10.5)
    ax1.legend(loc="upper left", frameon=False, fontsize=10.2)

    kv_mha = 52.43 * (L / 100.0)
    kv_gqa = 13.11 * (L / 100.0)
    kv_mla = 3.69 * (L / 100.0)

    style_ax(
        ax2,
        title="(b) Per-Request KV Cache Slope",
        xlabel="Context Length $L$ (K tokens)",
        ylabel="KV VRAM (GB)",
        grid_axis="both",
        title_size=12.4,
        label_size=11.8,
        tick_size=10.5,
    )
    ax2.plot(L, kv_mha, color=RED, linewidth=2.4, label="MHA (52.4 GB)", zorder=4)
    ax2.plot(L, kv_gqa, color=AMBER, linewidth=2.3, label="GQA (13.1 GB)", zorder=4)
    ax2.plot(L, kv_mla, color=BLUE, linewidth=2.6, label="MLA (3.7 GB)", zorder=5)
    ax2.fill_between(L, 0, kv_mla, color=BLUE_TINT, alpha=0.85, zorder=2)

    ax2.annotate(
        "", xy=(94, 49.0), xytext=(94, 4.2),
        arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.4),
        zorder=5,
    )
    ax2.text(91.5, 28.0, "14.2x\nsaved", fontsize=10.5, fontweight="bold", color=BLUE, ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.15", facecolor=BG_PAPER, edgecolor="none", alpha=0.9))

    ax2.set_xlim(0, 105)
    ax2.set_ylim(0, 60)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xticklabels(["0", "25K", "50K", "75K", "100K"], fontsize=10.5)
    ax2.set_yticks([0, 15, 30, 45, 60])
    ax2.legend(loc="upper left", frameon=False, fontsize=10.0)

    save_exact(fig, "n_v2_ch02_quad_vs_kv.png")


# ============================================================================
# 3. n_v2_ch03_repetition_penalty.png
# ============================================================================
def build_ch03_repetition_penalty():
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER,
        gridspec_kw={"height_ratios": [1.0, 1.18]}
    )
    fig.subplots_adjust(left=0.145, right=0.96, top=0.95, bottom=0.10, hspace=0.28)

    ax1.set_facecolor(BG_PAPER)
    ax1.set_xlim(0, 10.3)
    ax1.set_ylim(0, 6)
    ax1.axis("off")

    ax1.text(5.15, 5.55, "(a) Greedy Loop at T=0: A -> B -> A",
             fontsize=11.2, fontweight="bold", color=INK, ha="center", va="center")

    def draw_pill(ax, x, y, w, h, text, fc, ec, tc, lw=1.5, fs=11.2):
        box = FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.25",
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
        )
        ax.add_patch(box)
        ax.text(x, y, text, fontsize=fs, fontweight="bold", color=tc, ha="center", va="center", zorder=4)

    draw_pill(ax1, 0.95, 3.3, 1.45, 1.05, "Prior", AMBER_TINT, AMBER_MID, AMBER, fs=10.5)
    draw_pill(ax1, 3.45, 3.3, 1.65, 1.15, "Tok A", RED_TINT, RED, RED, lw=1.8, fs=11.0)
    draw_pill(ax1, 6.25, 3.3, 1.65, 1.15, "Tok B", RED_TINT, RED, RED, lw=1.8, fs=11.0)
    draw_pill(ax1, 9.05, 3.3, 1.50, 0.98, "New C", BLUE_TINT, BLUE_MID, MUTED, lw=1.1, fs=10.2)

    ax1.annotate("", xy=(2.48, 3.3), xytext=(1.82, 3.3),
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.6))
    ax1.annotate("", xy=(5.26, 3.3), xytext=(4.42, 3.3),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=2.0))
    ax1.annotate("", xy=(8.15, 3.3), xytext=(7.22, 3.3),
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.2, linestyle="--"))
    ax1.text(7.68, 3.78, "X", fontsize=12.0, fontweight="bold", color=RED, ha="center", va="center")

    loop = FancyArrowPatch(
        (6.25, 2.55), (3.45, 2.55),
        connectionstyle="arc3,rad=-0.42",
        arrowstyle="->,head_width=5,head_length=6",
        color=RED, linewidth=2.2, zorder=4
    )
    ax1.add_patch(loop)
    ax1.text(5.15, 1.38, "Attention echo boosts old tokens;\nT=0 always picks the top logit",
             fontsize=9.2, fontweight="bold", color=RED, ha="center", va="center")
    ax1.text(5.15, 0.42, "Seen tokens dominate; new token C never sampled",
             fontsize=9.0, color=MUTED, ha="center", va="center")

    ax2.set_facecolor(BG_PAPER)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color(SPINE)
    ax2.spines["bottom"].set_color(SPINE)
    ax2.grid(True, axis="y", color=GRID, linestyle="--", linewidth=0.85, alpha=0.85)
    ax2.set_axisbelow(True)

    ax2.set_title("(b) Presence Penalty (-a): C Wins",
                  fontsize=11.2, fontweight="bold", color=INK, pad=8, x=0.48)

    cats = ["Token A\n(seen)", "Token B\n(seen)", "Token C\n(new)"]
    x_pos = np.arange(len(cats))
    z_orig = [4.4, 4.1, 3.5]
    z_pen  = [2.6, 2.3, 3.5]

    w = 0.34
    b1 = ax2.bar(x_pos - w / 2, z_orig, width=w, color=RED_TINT, edgecolor=RED,
                 linewidth=1.3, linestyle="--", label="Original logit z", zorder=3)
    b2 = ax2.bar(x_pos + w / 2, z_pen, width=w, color=[AMBER_MID, AMBER_MID, GREEN],
                 edgecolor=INK, linewidth=1.0, label="Penalized z' = z - a", zorder=4)

    for i in (0, 1):
        ax2.annotate(
            "-a", xy=(x_pos[i] + w / 2, z_pen[i] + 0.12),
            xytext=(x_pos[i] + w / 2, z_orig[i] + 0.15),
            fontsize=11.0, fontweight="bold", color=RED, ha="center", va="bottom",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.4),
            zorder=5,
        )

    ax2.text(x_pos[2] + w / 2, z_pen[2] + 0.24, "C wins!",
             fontsize=11.0, fontweight="bold", color=GREEN, ha="center", va="bottom", zorder=5)

    for bar, val in zip(b1, z_orig):
        ax2.text(bar.get_x() + bar.get_width() / 2, val / 2, f"{val:.1f}",
                 fontsize=10.5, color=RED, ha="center", va="center", fontweight="bold", zorder=5)
    for idx, (bar, val) in enumerate(zip(b2, z_pen)):
        tc = BG_PAPER if idx == 2 else INK
        ax2.text(bar.get_x() + bar.get_width() / 2, val / 2, f"{val:.1f}",
                 fontsize=10.5, color=tc, ha="center", va="center", fontweight="bold", zorder=5)

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(cats, fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 6.4)
    ax2.set_yticks([0, 2, 4])
    ax2.set_ylabel("Logit Score", fontsize=11.8)
    ax2.tick_params(axis="y", labelsize=10.5)
    ax2.legend(loc="upper right", frameon=False, fontsize=9.8)

    save_exact(fig, "n_v2_ch03_repetition_penalty.png")


# ============================================================================
# 4. n_v2_ch04_edge_cloud_tiers.png
# ============================================================================
def build_ch04_edge_cloud_tiers():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.19, right=0.95, top=0.93, bottom=0.16)

    models = ["1.5B", "7B", "32B", "72B", "235B\nMoE"]
    params = np.array([1.5, 7.0, 32.0, 72.0, 235.0])
    vram = 0.6 * params
    colors = [GREEN, GREEN, BLUE, BLUE, AMBER]

    style_ax(
        ax,
        xlabel="Total Parameters (INT4 Quantized)",
        ylabel=r"Est. VRAM $\approx 0.6N$ (GB)",
        grid_axis="y",
        label_size=12.0,
        tick_size=10.8,
    )

    ax.set_yscale("log")
    x = np.arange(len(models))
    bars = ax.bar(x, vram, width=0.54, color=colors, edgecolor=INK, linewidth=1.0, zorder=3)

    lines = [
        (4.0, "Phone 4 GB"),
        (16.0, "Laptop 16 GB"),
        (48.0, "Single GPU 48 GB"),
    ]
    for y_val, lbl in lines:
        ax.axhline(y_val, color=RED, linestyle="--", linewidth=1.45, zorder=4)
        ax.text(
            -0.42, y_val * 1.13, lbl,
            fontsize=10.2, fontweight="bold", color=RED, ha="left", va="bottom",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
            zorder=5,
        )

    inside_y = [None, 2.1, 9.8, 25.0, 82.0]
    for bar, val, iy in zip(bars, vram, inside_y):
        txt = f"{val:.1f}" if val < 100 else f"{val:.0f}"
        cx = bar.get_x() + bar.get_width() / 2.0
        if iy is None:
            ax.text(
                cx, val * 1.16, f"{txt} GB",
                fontsize=10.5, fontweight="bold", color=INK, ha="center", va="bottom",
                bbox=dict(boxstyle="round,pad=0.10", facecolor=BG_PAPER, edgecolor="none", alpha=0.88),
                zorder=5,
            )
        else:
            ax.text(
                cx, iy, f"{txt}\nGB",
                fontsize=10.2, fontweight="bold", color=BG_PAPER, ha="center", va="center",
                zorder=5,
            )

    ax.text(4.48, 195, "Cloud Multi-GPU Cluster", fontsize=10.2, fontweight="bold", color=AMBER, ha="right", va="center")

    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=10.8, fontweight="bold")
    ax.set_xlim(-0.55, 4.55)
    ax.set_ylim(0.45, 290)
    ax.set_yticks([1, 4, 16, 48, 150])
    ax.set_yticklabels(["1", "4", "16", "48", "150"], fontsize=10.8)
    ax.minorticks_off()

    save_exact(fig, "n_v2_ch04_edge_cloud_tiers.png")


# ============================================================================
# 5. n_v2_ch06_passk_gap.png
# ============================================================================
def build_ch06_passk_gap():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.205, right=0.95, top=0.93, bottom=0.14)

    k = np.arange(1, 13)
    p = 0.3
    passk = (1.0 - (1.0 - p) ** k) * 100.0
    blind = np.full_like(k, p * 100.0, dtype=float)

    style_ax(
        ax,
        xlabel=r"Independent Samples $k$",
        ylabel="Task Pass Rate (%)",
        grid_axis="both",
        label_size=12.4,
        tick_size=10.8,
    )

    ax.axhline(100.0, color=SPINE, linestyle=":", linewidth=1.1, zorder=2)
    ax.fill_between(k, blind, passk, color=BLUE_TINT, alpha=0.90, zorder=2)

    ax.plot(k, passk, "-o", color=BLUE, linewidth=2.5, markersize=5.2,
            label=r"With verifier: $\mathrm{Pass}@k$", zorder=4)
    ax.plot(k, blind, "--", color=RED, linewidth=2.0,
            label=r"Blind guess: $p = 30\%$", zorder=3)

    ax.scatter([4, 12], [passk[3], passk[11]], color=AMBER, s=46, zorder=5)
    ax.annotate(
        f"$k=4$: {passk[3]:.1f}%",
        xy=(4, passk[3]), xytext=(5.5, 58.0),
        fontsize=11.0, fontweight="bold", color=AMBER, ha="left", va="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3),
        zorder=6,
    )
    ax.text(11.8, 93.0, f"{passk[11]:.1f}%", fontsize=11.0, fontweight="bold",
            color=BLUE, ha="right", va="top")

    ax.text(7.2, 46.0, "Verifier unlocks\nexponential gain",
            fontsize=10.8, fontweight="bold", color=BLUE, ha="center", va="center")
    ax.text(7.2, 21.0, "Without a ground-truth judge,\nextra draws cannot be filtered",
            fontsize=9.8, fontweight="bold", color=RED, ha="center", va="center")

    ax.set_xlim(0.7, 12.4)
    ax.set_ylim(0, 108)
    ax.set_xticks([1, 2, 4, 6, 8, 10, 12])
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_yticklabels(["0%", "20%", "40%", "60%", "80%", "100%"], fontsize=10.5)
    ax.legend(loc="lower right", frameon=True, facecolor=BG_PAPER, edgecolor=GRID, fontsize=9.8)

    save_exact(fig, "n_v2_ch06_passk_gap.png")


# ============================================================================
# 6. n_v2_ch07_variance_circle.png
# ============================================================================
def build_ch07_variance_circle():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.19, right=0.96, top=0.94, bottom=0.14)

    style_ax(
        ax,
        xlabel=r"Signal Coefficient $\sqrt{\bar{\alpha}_t}$",
        ylabel=r"Noise Coefficient $\sqrt{1 - \bar{\alpha}_t}$",
        grid_axis="both",
        label_size=12.0,
        tick_size=10.8,
    )
    ax.set_aspect("equal", adjustable="box")

    theta = np.linspace(0, np.pi / 2, 240)
    xc, yc = np.cos(theta), np.sin(theta)

    ax.plot([0, 1], [1, 0], color=RED, linestyle="--", linewidth=1.6, zorder=2)
    ax.scatter([0.5], [0.5], color=RED, s=30, zorder=4)
    ax.annotate(
        "Linear mix\nVar drops to 0.5",
        xy=(0.48, 0.50), xytext=(0.24, 0.56),
        fontsize=9.8, fontweight="bold", color=RED, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.9),
        zorder=5,
    )

    ax.plot(xc, yc, color=BLUE, linewidth=2.8, zorder=4)

    th_a = np.linspace(0.20, 0.52, 40)
    ax.plot(1.06 * np.cos(th_a), 1.06 * np.sin(th_a), color=BLUE_MID, lw=1.5)
    ax.annotate("", xy=(1.06 * math.cos(0.55), 1.06 * math.sin(0.55)),
                xytext=(1.06 * math.cos(0.50), 1.06 * math.sin(0.50)),
                arrowprops=dict(arrowstyle="->", color=BLUE_MID, lw=1.6))
    ax.text(1.09, 0.45, "$t$ grows", fontsize=10.2, fontweight="bold", color=BLUE_MID, ha="center")

    px, py = 0.8, 0.6
    tri = Polygon([[0, 0], [px, 0], [px, py]], closed=True, facecolor=BLUE_TINT, edgecolor="none", alpha=0.85, zorder=1)
    ax.add_patch(tri)
    ax.plot([0, px], [0, py], color=AMBER, linewidth=2.2, zorder=4)
    ax.plot([px, px], [0, py], color=GREEN, linewidth=1.8, linestyle="-.", zorder=4)
    ax.plot([0, px], [0, 0], color=BLUE, linewidth=2.2, zorder=4)

    sq = 0.055
    ax.plot([px - sq, px - sq, px], [0, sq, sq], color=INK, linewidth=1.1, zorder=4)

    ax.scatter([1.0, px, 0.0], [0.0, py, 1.0], color=[GREEN, AMBER, RED], s=[55, 65, 55], zorder=6)

    ax.text(0.42, 0.36, r"$r=1$", fontsize=11.5, fontweight="bold", color=AMBER, rotation=37, ha="center", va="center")
    ax.text(0.40, 0.045, "0.8", fontsize=11.0, fontweight="bold", color=BLUE, ha="center", va="bottom")
    ax.text(0.765, 0.42, "0.6", fontsize=11.0, fontweight="bold", color=GREEN, ha="right", va="center",
            bbox=dict(boxstyle="round,pad=0.06", facecolor=BLUE_TINT, edgecolor="none", alpha=0.92), zorder=5)

    ax.annotate(
        r"Mid $\bar{\alpha}_t = 0.64$" + "\n" + r"$(0.8,\,0.6)$",
        xy=(px, py), xytext=(0.79, 0.86),
        fontsize=10.6, fontweight="bold", color=AMBER, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax.annotate(
        r"$t=0$ clean" + "\n" + r"$(1,0)$",
        xy=(1.0, 0.02), xytext=(1.11, 0.22),
        fontsize=10.0, fontweight="bold", color=GREEN, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.12", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax.text(0.06, 1.04, r"Pure noise $(0,1)$", fontsize=10.5, fontweight="bold",
            color=RED, ha="left", va="bottom")

    ax.text(
        0.59, 1.24,
        r"$(\sqrt{\bar{\alpha}_t})^2 + (\sqrt{1-\bar{\alpha}_t})^2 = 1 \;\Rightarrow\; \mathrm{Var}(x_t) = 1$",
        fontsize=10.8, fontweight="bold", color=BLUE, ha="center", va="center",
    )

    ax.set_xlim(-0.04, 1.26)
    ax.set_ylim(-0.04, 1.35)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])

    save_exact(fig, "n_v2_ch07_variance_circle.png")


# ============================================================================
# Helper for structured 4:5 vertical diagrams (c_v2_*)
# ============================================================================
def _init_struct_canvas():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    ax.set_facecolor(BG_PAPER)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 125)
    ax.axis("off")
    return fig, ax


def _card(ax, x, y, w, h, fc=BLUE_TINT, ec=BLUE_BDR, lw=1.3, radius=2.2, zorder=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.2,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder
    )
    ax.add_patch(patch)
    return patch


# ============================================================================
# 7. c_v2_ch05_frr_alignment_tax.png (4:5 vertical, 1200x1500)
# ============================================================================
def build_c_v2_ch05_frr_alignment_tax():
    fig, ax = _init_struct_canvas()

    # Top Zone (~53%): Over-expanded safety boundary -> False Refusal Zone
    _card(ax, 3.5, 61, 93, 60, fc=BLUE_TINT, ec=BLUE_BDR, lw=1.4)
    ax.text(50, 116.4, "1. Over-Expanded Safety Boundary (FRR)",
            fontsize=10.6, fontweight="bold", color=BLUE, ha="center", va="center")

    # Left: Safe benign zone
    _card(ax, 6.0, 74.5, 34, 29.2, fc=GREEN_TINT, ec=GREEN, lw=1.3, radius=1.8)
    ax.text(23.0, 99.6, "Benign Zone", fontsize=9.8, fontweight="bold", color=GREEN, ha="center", va="center")
    ax.text(23.0, 89.4, "Normal code &\nscience prompts", fontsize=8.6, color=INK, ha="center", va="center")
    ax.text(23.0, 79.4, "Allowed", fontsize=9.0, fontweight="bold", color=GREEN, ha="center", va="center")

    # Middle: False refusal overlap zone
    _card(ax, 41.5, 74.5, 32.5, 29.2, fc=RED_TINT, ec=RED, lw=1.6, radius=1.8)
    ax.text(57.75, 99.6, "False Refusal", fontsize=9.6, fontweight="bold", color=RED, ha="center", va="center")
    ax.text(57.75, 89.4, "\"How to kill a\nzombie process?\"", fontsize=8.2, style="italic", color=INK, ha="center", va="center")
    ax.text(57.75, 79.4, "Blocked\nby mistake!", fontsize=8.0, fontweight="bold", color=RED, ha="center", va="center")

    # Right: True unsafe zone
    _card(ax, 75.5, 74.5, 18.5, 29.2, fc="#EDE7DD", ec=MUTED, lw=1.2, radius=1.8)
    ax.text(84.75, 99.6, "Harmful", fontsize=9.2, fontweight="bold", color=MUTED, ha="center", va="center")
    ax.text(84.75, 89.4, "True\nrisks", fontsize=8.5, color=MUTED, ha="center", va="center")
    ax.text(84.75, 79.4, "Blocked", fontsize=8.4, fontweight="bold", color=MUTED, ha="center", va="center")

    # Boundary shift arrow
    ax.annotate("", xy=(42.5, 106.5), xytext=(72.5, 106.5),
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.8))
    ax.text(57.5, 108.2, "Boundary pushed too far", fontsize=8.2, fontweight="bold", color=RED, ha="center", va="bottom")

    # Formula bar inside top zone
    _card(ax, 9, 63.8, 82, 9.0, fc=BG_PAPER, ec=BLUE_BDR, lw=1.1, radius=1.5)
    ax.text(50, 68.3, r"$\mathrm{FRR} = N_{\mathrm{FR}} / N_{\mathrm{benign}}$  (False Refusal Rate)",
            fontsize=9.8, fontweight="bold", color=INK, ha="center", va="center")

    # Bottom Zone (~47%): Alignment Tax Balance
    _card(ax, 3.5, 4, 93, 53, fc=AMBER_TINT, ec="#D7BE92", lw=1.4)
    ax.text(50, 51.2, r"2. Alignment Tax Balance ($\Delta A$)",
            fontsize=10.8, fontweight="bold", color=AMBER, ha="center", va="center")

    # Bar comparison (Base vs Aligned accuracy)
    _card(ax, 8, 23, 39, 23, fc=BG_PAPER, ec=BLUE, lw=1.4, radius=1.8)
    ax.text(27.5, 40.8, r"Base Accuracy $A_{\mathrm{base}}$", fontsize=9.2, fontweight="bold", color=BLUE, ha="center", va="center")
    _card(ax, 12, 26.5, 31, 7.2, fc=BLUE, ec=BLUE, lw=0.8, radius=1.0)
    ax.text(27.5, 30.1, "e.g. 84.0%", fontsize=9.6, fontweight="bold", color=BG_PAPER, ha="center", va="center")

    _card(ax, 53, 23, 39, 23, fc=BG_PAPER, ec=RED, lw=1.4, radius=1.8)
    ax.text(72.5, 40.8, r"Aligned $A_{\mathrm{aligned}}$", fontsize=9.2, fontweight="bold", color=RED, ha="center", va="center")
    _card(ax, 56.5, 26.5, 24.5, 7.2, fc=RED, ec=RED, lw=0.8, radius=1.0)
    ax.text(68.75, 30.1, "79.5%", fontsize=9.4, fontweight="bold", color=BG_PAPER, ha="center", va="center")
    ax.annotate("", xy=(82.5, 35.5), xytext=(89, 35.5),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.3))
    ax.text(86.5, 30.1, r"$-\Delta A$", fontsize=9.0, fontweight="bold", color=RED, ha="center", va="center")

    # Bottom formula box
    _card(ax, 9, 6.8, 82, 13.0, fc=BG_PAPER, ec=AMBER_MID, lw=1.2, radius=1.5)
    ax.text(50, 16.0, r"$\Delta A = A_{\mathrm{base}} - A_{\mathrm{aligned}}$",
            fontsize=10.6, fontweight="bold", color=INK, ha="center", va="center")
    ax.text(50, 10.2, "Coarse penalties hurt both\nhelpfulness and reasoning",
            fontsize=8.2, color=MUTED, ha="center", va="center")

    save_exact(fig, "c_v2_ch05_frr_alignment_tax.png")


# ============================================================================
# 8. c_v2_ch08_gateway_filter.png (4:5 vertical, 1200x1500)
# ============================================================================
def build_c_v2_ch08_gateway_filter():
    fig, ax = _init_struct_canvas()

    # Step 1: Indirect prompt injection request R_i
    _card(ax, 6, 92, 88, 28, fc=RED_TINT, ec=RED, lw=1.5, radius=2.2)
    ax.text(50, 114.2, "1. Untrusted Input -> Tools $R_i$",
            fontsize=10.6, fontweight="bold", color=RED, ha="center", va="center")
    ax.text(50, 107.2, "Hidden webpage prompt injection asks for:",
            fontsize=8.6, color=INK, ha="center", va="center")

    chips_r = [
        (9.5, "read_repo", BLUE_TINT, BLUE),
        (37.5, "push_git", RED_TINT, RED),
        (65.5, "send_mail", RED_TINT, RED),
    ]
    for cx, txt, fc, ec in chips_r:
        _card(ax, cx, 95, 25, 8.5, fc=fc, ec=ec, lw=1.3, radius=1.4)
        ax.text(cx + 12.5, 99.2, txt, fontsize=8.8, fontfamily="monospace", fontweight="bold", color=ec, ha="center", va="center")

    ax.annotate("", xy=(50, 81.5), xytext=(50, 91.5),
                arrowprops=dict(arrowstyle="->,head_width=0.4,head_length=0.5", color=BLUE, lw=2.2))

    # Step 2: Deterministic Security Gateway P ∩ R_i
    _card(ax, 6, 43.5, 88, 37.5, fc=BLUE_TINT, ec=BLUE, lw=1.8, radius=2.2)
    ax.text(50, 76.2, r"2. Security Gateway: $E_i = P \cap R_i$",
            fontsize=10.8, fontweight="bold", color=BLUE, ha="center", va="center")

    _card(ax, 10, 57.5, 80, 14.2, fc=BG_PAPER, ec=BLUE_BDR, lw=1.2, radius=1.6)
    ax.text(50, 68.0, "Static User Allowlist $P$ (Task Policy):",
            fontsize=8.8, fontweight="bold", color=BLUE, ha="center", va="center")
    _card(ax, 17, 59.0, 29, 6.2, fc=GREEN_TINT, ec=GREEN, lw=1.1, radius=1.2)
    ax.text(31.5, 62.1, "read_repo", fontsize=8.6, fontfamily="monospace", fontweight="bold", color=GREEN, ha="center", va="center")
    _card(ax, 54, 59.0, 29, 6.2, fc=GREEN_TINT, ec=GREEN, lw=1.1, radius=1.2)
    ax.text(68.5, 62.1, "run_tests", fontsize=8.6, fontfamily="monospace", fontweight="bold", color=GREEN, ha="center", va="center")

    ax.text(50, 50.0, "Intersection strips $R_i \\setminus P$ in code\n(the model cannot override the gateway)",
            fontsize=8.2, fontweight="bold", color=INK, ha="center", va="center")

    ax.annotate("", xy=(26, 32), xytext=(42, 43.0),
                arrowprops=dict(arrowstyle="->,head_width=0.4,head_length=0.5", color=GREEN, lw=2.0))
    ax.annotate("", xy=(72, 32), xytext=(58, 43.0),
                arrowprops=dict(arrowstyle="->,head_width=0.4,head_length=0.5", color=RED, lw=2.0))

    # Step 3 Left: Granted E_i
    _card(ax, 5, 5, 41, 26.5, fc=GREEN_TINT, ec=GREEN, lw=1.6, radius=2.0)
    ax.text(25.5, 26.5, r"Granted: $E_i$", fontsize=10.5, fontweight="bold", color=GREEN, ha="center", va="center")
    _card(ax, 10.5, 14.5, 30, 8.0, fc=BG_PAPER, ec=GREEN, lw=1.2, radius=1.2)
    ax.text(25.5, 18.5, "read_repo", fontsize=9.2, fontfamily="monospace", fontweight="bold", color=GREEN, ha="center", va="center")
    ax.text(25.5, 9.0, r"Allowed ($\subseteq P$)", fontsize=8.8, fontweight="bold", color=GREEN, ha="center", va="center")

    # Step 3 Right: Blocked R_i \ P
    _card(ax, 51, 5, 44, 26.5, fc=RED_TINT, ec=RED, lw=1.6, radius=2.0)
    ax.text(73, 26.5, r"Blocked: $R_i \setminus P$", fontsize=10.5, fontweight="bold", color=RED, ha="center", va="center")
    _card(ax, 55, 16.5, 36, 6.2, fc=BG_PAPER, ec=RED, lw=1.1, radius=1.1)
    ax.text(73, 19.6, "X  push_git", fontsize=8.8, fontfamily="monospace", fontweight="bold", color=RED, ha="center", va="center")
    _card(ax, 55, 8.8, 36, 6.2, fc=BG_PAPER, ec=RED, lw=1.1, radius=1.1)
    ax.text(73, 11.9, "X  send_mail", fontsize=8.8, fontfamily="monospace", fontweight="bold", color=RED, ha="center", va="center")

    save_exact(fig, "c_v2_ch08_gateway_filter.png")


# ============================================================================
# 9. c_v2_ch08_greenlist_watermark.png (4:5 vertical, 1200x1500)
# ============================================================================
def build_c_v2_ch08_greenlist_watermark():
    fig, ax = _init_struct_canvas()

    # Top Zone: Red/Green Vocabulary Split
    _card(ax, 4, 54, 92, 66, fc=BLUE_TINT, ec=BLUE_BDR, lw=1.5, radius=2.2)
    ax.text(50, 114.5, "1. Green-List Split Generation",
            fontsize=11.0, fontweight="bold", color=BLUE, ha="center", va="center")

    _card(ax, 9, 99.5, 35, 9.5, fc=BG_PAPER, ec=BLUE_BDR, lw=1.2, radius=1.4)
    ax.text(26.5, 104.2, "Prev token $w_{t-1}$", fontsize=9.0, fontweight="bold", color=INK, ha="center", va="center")

    ax.annotate("", xy=(55.5, 104.2), xytext=(44.5, 104.2),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))

    _card(ax, 56, 99.5, 35, 9.5, fc=BG_PAPER, ec=BLUE, lw=1.3, radius=1.4)
    ax.text(73.5, 104.2, "Hash(key, $w_{t-1}$)", fontsize=9.0, fontweight="bold", color=BLUE, ha="center", va="center")

    ax.annotate("", xy=(50, 91.5), xytext=(50, 99.0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))

    _card(ax, 8, 72.5, 40, 18.5, fc=GREEN_TINT, ec=GREEN, lw=1.6, radius=1.6)
    ax.text(28, 86.8, r"Green List ($\gamma = 1/2$)", fontsize=9.2, fontweight="bold", color=GREEN, ha="center", va="center")
    ax.text(28, 80.5, r"Logits $+\delta$ boost", fontsize=8.8, fontweight="bold", color=INK, ha="center", va="center")
    ax.text(28, 75.5, "Higher sample odds", fontsize=8.2, color=GREEN, ha="center", va="center")

    _card(ax, 52, 72.5, 40, 18.5, fc=RED_TINT, ec=RED, lw=1.4, radius=1.6)
    ax.text(72, 86.8, r"Red List ($1-\gamma=1/2$)", fontsize=9.2, fontweight="bold", color=RED, ha="center", va="center")
    ax.text(72, 80.5, "No bias added (+0)", fontsize=8.8, color=INK, ha="center", va="center")
    ax.text(72, 75.5, "Suppressed relatively", fontsize=8.2, color=RED, ha="center", va="center")

    _card(ax, 9, 57.2, 82, 12.0, fc=BG_PAPER, ec=BLUE, lw=1.2, radius=1.5)
    ax.text(50, 65.4, r"Coincidence Bound: $P_{\mathrm{coincide}} = 2^{-k}$",
            fontsize=10.2, fontweight="bold", color=BLUE, ha="center", va="center")
    ax.text(50, 59.8, "Random k-step streak shrinks exponentially",
            fontsize=8.0, color=MUTED, ha="center", va="center")

    # Bottom Zone: 3 Failure Boundaries
    _card(ax, 4, 4, 92, 46, fc=AMBER_TINT, ec="#D7BE92", lw=1.5, radius=2.2)
    ax.text(50, 44.8, "2. Three Engineering Failure Boundaries",
            fontsize=10.8, fontweight="bold", color=AMBER, ha="center", va="center")

    bounds = [
        (30.5, "1. Paraphrasing & Synonym Edits",
         "Rewording scrambles history & signal"),
        (18.5, "2. Short Text (< 50 Tokens)",
         "Too few steps k -> low statistical power"),
        (6.5, "3. Low-Entropy Code & Formats",
         r"Syntax allows 1 token; $+\delta$ breaks code"),
    ]
    for by, btitle, bdesc in bounds:
        _card(ax, 8.5, by, 83, 10.2, fc=BG_PAPER, ec=RED, lw=1.2, radius=1.4)
        ax.text(11.5, by + 6.9, btitle, fontsize=9.0, fontweight="bold", color=RED, ha="left", va="center")
        ax.text(11.5, by + 2.8, bdesc, fontsize=8.0, color=INK, ha="left", va="center")

    save_exact(fig, "c_v2_ch08_greenlist_watermark.png")


if __name__ == "__main__":
    build_ch01_highdim_ortho()
    build_ch02_quad_vs_kv()
    build_ch03_repetition_penalty()
    build_ch04_edge_cloud_tiers()
    build_ch06_passk_gap()
    build_ch07_variance_circle()
    build_c_v2_ch05_frr_alignment_tax()
    build_c_v2_ch08_gateway_filter()
    build_c_v2_ch08_greenlist_watermark()
    print("All 9 English half-column diagrams generated successfully.")
