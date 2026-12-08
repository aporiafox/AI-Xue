# -*- coding: utf-8 -*-
"""
《AI学》v12.1 下册 6 张原生数学半栏图生成脚本
规格：1200 x 1500 px（4:5 竖版，figsize=(4.0, 5.0) @ 300 DPI）
配色：暖纸底 #FFFDF9 · 理智蓝 #2C6485 · 琥珀金 #8C5E22 · 砖红 #B84A39 · 森林绿 #3A7D5C
"""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Arc, Polygon
import numpy as np
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 统一视觉色板（严格无外框、无投影、暖纸融底）
BG_PAPER   = "#FFFDF9"
INK        = "#23211F"
MUTED      = "#5F5850"
SPINE      = "#968D80"
GRID       = "#E6DFD2"

BLUE       = "#2C6485"
BLUE_MID   = "#5B8FA8"
BLUE_TINT  = "#EEF4F8"

AMBER      = "#8C5E22"
AMBER_MID  = "#C88E3B"
AMBER_TINT = "#F8F2E4"

RED        = "#B84A39"
RED_TINT   = "#FAF0EE"

GREEN      = "#3A7D5C"
GREEN_TINT = "#EBF5EF"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Segoe UI Symbol"],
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
             title_size=13.5, label_size=13.0, tick_size=11.5):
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
        assert im.size == (1200, 1500), f"{filename} size mismatch: {im.size}"
    print(f"[OK] {out_path.name} -> 1200x1500 px")


# ============================================================================
# 图 1: n_v2_ch01_highdim_ortho.png (1.2 节)
# d = 3, 64, 4096 下随机单位向量内积 u·v 的概率密度对比
# ============================================================================
def build_ch01_highdim_ortho():
    fig, axes = plt.subplots(
        3, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER, sharex=True
    )
    fig.subplots_adjust(left=0.17, right=0.95, top=0.95, bottom=0.13, hspace=0.34)

    x = np.linspace(-0.9995, 0.9995, 1600)

    def dot_pdf(d, xv):
        # 精确对数计算避免 Gamma 溢出: log_c = lgamma(d/2) - 0.5*log(pi) - lgamma((d-1)/2)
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
            "title": r"$d = 3$ 维（均匀平铺）",
            "sigma_txt": r"$\sigma = 1/\sqrt{3} \approx 0.577$",
            "note_xy": (0.48, 0.63),
        },
        {
            "d": 64,
            "color": GREEN,
            "tint": GREEN_TINT,
            "ylim": (0, 4.1),
            "yticks": [0, 2, 4],
            "title": r"$d = 64$ 维（向零收拢）",
            "sigma_txt": r"$\sigma = 1/\sqrt{64} = 0.125$",
            "note_xy": (0.58, 2.75),
        },
        {
            "d": 4096,
            "color": BLUE,
            "tint": BLUE_TINT,
            "ylim": (0, 31.0),
            "yticks": [0, 15, 30],
            "title": r"$d = 4096$ 维（近正交尖峰）",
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
            ylabel="概率密度" if idx == 1 else None,
            grid_axis="y",
            title_size=13.0,
            label_size=13.0,
            tick_size=11.0,
        )
        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(*cfg["ylim"])
        ax.set_yticks(cfg["yticks"])

        # 垂直零点参考线（夹角 90° 正交）
        ax.axvline(0.0, color=RED, linestyle=":", linewidth=1.15, alpha=0.85, zorder=2)

        # 绘制密度曲线与 ±σ 阴影带
        ax.plot(x, y, color=cfg["color"], linewidth=2.2, zorder=4)
        mask_sig = np.abs(x) <= sigma
        ax.fill_between(x, 0, y, color=cfg["tint"], alpha=0.75, zorder=2)
        ax.fill_between(x[mask_sig], 0, y[mask_sig], color=cfg["color"], alpha=0.22, zorder=3)

        # ±σ 标尺文字
        ax.text(
            cfg["note_xy"][0], cfg["note_xy"][1], cfg["sigma_txt"],
            fontsize=11.5, fontweight="bold", color=cfg["color"],
            ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", facecolor=BG_PAPER, edgecolor="none", alpha=0.9),
            zorder=5,
        )

        if d == 3:
            ax.plot([-1, -1], [0, 0.5], color=AMBER, linewidth=1.6, linestyle="--", zorder=3)
            ax.plot([1, 1], [0, 0.5], color=AMBER, linewidth=1.6, linestyle="--", zorder=3)
            ax.text(-0.58, 0.63, r"$\pm\sigma$ 区间", fontsize=11.0, color=MUTED, ha="center", va="center")
        elif d == 4096:
            ax.annotate(
                r"$\theta \approx 90^\circ$",
                xy=(0.0, 25.5), xytext=(-0.52, 23.0),
                fontsize=11.5, fontweight="bold", color=RED, ha="center", va="center",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2, shrinkA=2, shrinkB=4),
                zorder=5,
            )

    axes[-1].set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    axes[-1].set_xticklabels(["-1", "-0.5", "0", "0.5", "1"], fontsize=11.5)
    axes[-1].set_xlabel(r"随机单位向量内积 $u \cdot v = \cos\theta$", fontsize=13.0, labelpad=6, color=INK)

    save_exact(fig, "n_v2_ch01_highdim_ortho.png")


# ============================================================================
# 图 2: n_v2_ch02_quad_vs_kv.png (2.2 节)
# 上图 O(L^2) 预填充算力抬升 vs 下图 MHA / GQA / MLA 线性 KV 显存落差
# ============================================================================
def build_ch02_quad_vs_kv():
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER, sharex=True
    )
    fig.subplots_adjust(left=0.19, right=0.95, top=0.94, bottom=0.12, hspace=0.32)

    L = np.linspace(0, 100, 250)  # 单位：K 词元（0 ~ 100K）

    # --- 上图：预填充二次方墙 ---
    flops_rel = (L / 10.0) ** 2       # 10K 为 1×，100K 为 100×
    lin_ref = L / 10.0                # 线性对照

    style_ax(
        ax1,
        title=r"(a) 预填充注意力算力 $O(L^2)$",
        ylabel="相对计算量 (倍)",
        grid_axis="both",
        title_size=13.5,
        label_size=12.5,
        tick_size=11.0,
    )
    ax1.plot(L, lin_ref, color=AMBER, linestyle="--", linewidth=1.6, label=r"线性参考 $O(L)$", zorder=3)
    ax1.plot(L, flops_rel, color=BLUE, linewidth=2.5, label=r"注意力 $O(L^2)$", zorder=4)
    ax1.fill_between(L, 0, flops_rel, color=BLUE_TINT, alpha=0.85, zorder=2)

    # 标出 10K (1x) 与 100K (100x)
    ax1.scatter([10, 100], [1, 100], color=RED, s=34, zorder=5)
    ax1.annotate(
        "10K→100K\n长度×10，算力×100",
        xy=(91, 83), xytext=(42, 54),
        fontsize=11.5, fontweight="bold", color=RED, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax1.set_xlim(0, 105)
    ax1.set_ylim(0, 118)
    ax1.set_yticks([0, 25, 50, 75, 100])
    ax1.set_yticklabels(["0", "25×", "50×", "75×", "100×"], fontsize=11.0)
    ax1.legend(loc="upper left", frameon=False, fontsize=11.0)

    # --- 下图：KV Cache 线性斜率落差（对照例 2.2 精确值）---
    # 例 2.2: 32层, d_h=128, b=2B, L=10^5 -> MHA=52.43 GB, GQA=13.11 GB, MLA=3.69 GB
    kv_mha = 52.43 * (L / 100.0)
    kv_gqa = 13.11 * (L / 100.0)
    kv_mla = 3.69 * (L / 100.0)

    style_ax(
        ax2,
        title="(b) 单请求 KV Cache 显存斜率",
        xlabel="上下文长度 $L$ (千词元)",
        ylabel="KV 显存 (GB)",
        grid_axis="both",
        title_size=13.5,
        label_size=12.5,
        tick_size=11.0,
    )
    ax2.plot(L, kv_mha, color=RED, linewidth=2.4, label="MHA (52.4 GB)", zorder=4)
    ax2.plot(L, kv_gqa, color=AMBER, linewidth=2.3, label="GQA (13.1 GB)", zorder=4)
    ax2.plot(L, kv_mla, color=BLUE, linewidth=2.6, label="MLA (3.7 GB)", zorder=5)
    ax2.fill_between(L, 0, kv_mla, color=BLUE_TINT, alpha=0.85, zorder=2)

    # 压缩倍率双向箭头（放在 x=94 避免碰右端数字）
    ax2.annotate(
        "", xy=(94, 49.0), xytext=(94, 4.2),
        arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.4),
        zorder=5,
    )
    ax2.text(91.5, 28.0, "省 14.2×", fontsize=11.5, fontweight="bold", color=BLUE, ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.15", facecolor=BG_PAPER, edgecolor="none", alpha=0.9))

    ax2.set_xlim(0, 105)
    ax2.set_ylim(0, 60)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xticklabels(["0", "25K", "50K", "75K", "100K"], fontsize=11.0)
    ax2.set_yticks([0, 15, 30, 45, 60])
    ax2.legend(loc="upper left", frameon=False, fontsize=10.8)

    save_exact(fig, "n_v2_ch02_quad_vs_kv.png")


# ============================================================================
# 图 3: n_v2_ch03_repetition_penalty.png (3.2 节)
# 上：零温贪心陷入 A->B->A 复读闭环  |  下：存在惩罚 -alpha 压低旧词，新词反超
# ============================================================================
def build_ch03_repetition_penalty():
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER,
        gridspec_kw={"height_ratios": [1.0, 1.18]}
    )
    fig.subplots_adjust(left=0.145, right=0.96, top=0.95, bottom=0.10, hspace=0.28)

    # --- 上半：零温贪心 A -> B -> A 闭环 ---
    ax1.set_facecolor(BG_PAPER)
    ax1.set_xlim(0, 10.3)
    ax1.set_ylim(0, 6)
    ax1.axis("off")

    ax1.text(5.05, 5.55, "(a) 零温贪心解码：A→B→A 复读闭环",
             fontsize=13.2, fontweight="bold", color=INK, ha="center", va="center")

    def draw_pill(ax, x, y, w, h, text, fc, ec, tc, lw=1.5, fs=12.5):
        box = FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.25",
            facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
        )
        ax.add_patch(box)
        ax.text(x, y, text, fontsize=fs, fontweight="bold", color=tc, ha="center", va="center", zorder=4)

    # 节点：上文 ... -> 词 A -> 词 B -> 词 A (循环)
    draw_pill(ax1, 0.95, 3.3, 1.45, 1.05, "前文", AMBER_TINT, AMBER_MID, AMBER)
    draw_pill(ax1, 3.45, 3.3, 1.65, 1.15, "词 A", RED_TINT, RED, RED, lw=1.8)
    draw_pill(ax1, 6.25, 3.3, 1.65, 1.15, "词 B", RED_TINT, RED, RED, lw=1.8)
    draw_pill(ax1, 9.05, 3.3, 1.50, 0.98, "新词 C", BLUE_TINT, BLUE_MID, MUTED, lw=1.1, fs=11.0)

    # 箭头：前文 -> A -> B
    ax1.annotate("", xy=(2.48, 3.3), xytext=(1.82, 3.3),
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.6))
    ax1.annotate("", xy=(5.26, 3.3), xytext=(4.42, 3.3),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=2.0))
    # 拒绝箭头 B -> C
    ax1.annotate("", xy=(8.15, 3.3), xytext=(7.22, 3.3),
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.2, linestyle="--"))
    ax1.text(7.68, 3.78, "×", fontsize=13.0, fontweight="bold", color=RED, ha="center", va="center")

    # 复读回环箭头 B -> A（底部大弧线）
    loop = FancyArrowPatch(
        (6.25, 2.55), (3.45, 2.55),
        connectionstyle="arc3,rad=-0.42",
        arrowstyle="->,head_width=5,head_length=6",
        color=RED, linewidth=2.2, zorder=4
    )
    ax1.add_patch(loop)
    ax1.text(5.05, 1.35, "注意力回声抬高旧词，T=0 必选最高分",
             fontsize=11.5, fontweight="bold", color=RED, ha="center", va="center")
    ax1.text(5.05, 0.55, "已出现词元持续占榜首，新词永不中签",
             fontsize=11.2, color=MUTED, ha="center", va="center")

    # --- 下半：存在惩罚 -alpha 破环（Logits 对比条形图）---
    ax2.set_facecolor(BG_PAPER)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color(SPINE)
    ax2.spines["bottom"].set_color(SPINE)
    ax2.grid(True, axis="y", color=GRID, linestyle="--", linewidth=0.85, alpha=0.85)
    ax2.set_axisbelow(True)

    ax2.set_title("(b) 施加存在惩罚 −α：旧词下压，新词反超",
                  fontsize=13.0, fontweight="bold", color=INK, pad=8, x=0.45)

    cats = ["词 A\n(已出现)", "词 B\n(已出现)", "新词 C\n(未出现)"]
    x_pos = np.arange(len(cats))
    z_orig = [4.4, 4.1, 3.5]
    z_pen  = [2.6, 2.3, 3.5]  # alpha = 1.8

    w = 0.34
    b1 = ax2.bar(x_pos - w / 2, z_orig, width=w, color=RED_TINT, edgecolor=RED,
                 linewidth=1.3, linestyle="--", label="原对数几率 z", zorder=3)
    b2 = ax2.bar(x_pos + w / 2, z_pen, width=w, color=[AMBER_MID, AMBER_MID, GREEN],
                 edgecolor=INK, linewidth=1.0, label="惩罚后 z' = z − α", zorder=4)

    # 向下惩罚箭头标注
    for i in (0, 1):
        ax2.annotate(
            "−α", xy=(x_pos[i] + w / 2, z_pen[i] + 0.12),
            xytext=(x_pos[i] + w / 2, z_orig[i] + 0.15),
            fontsize=11.5, fontweight="bold", color=RED, ha="center", va="bottom",
            arrowprops=dict(arrowstyle="->", color=RED, lw=1.4),
            zorder=5,
        )

    # 新词反超标注
    ax2.text(x_pos[2] + w / 2, z_pen[2] + 0.24, "新词反超!",
             fontsize=11.5, fontweight="bold", color=GREEN, ha="center", va="bottom", zorder=5)

    # 数值标注
    for bar, val in zip(b1, z_orig):
        ax2.text(bar.get_x() + bar.get_width() / 2, val / 2, f"{val:.1f}",
                 fontsize=11.0, color=RED, ha="center", va="center", fontweight="bold", zorder=5)
    for idx, (bar, val) in enumerate(zip(b2, z_pen)):
        tc = BG_PAPER if idx == 2 else INK
        ax2.text(bar.get_x() + bar.get_width() / 2, val / 2, f"{val:.1f}",
                 fontsize=11.0, color=tc, ha="center", va="center", fontweight="bold", zorder=5)

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(cats, fontsize=11.5, fontweight="bold")
    ax2.set_ylim(0, 6.4)
    ax2.set_yticks([0, 2, 4])
    ax2.set_ylabel("对数几率", fontsize=12.5)
    ax2.tick_params(axis="y", labelsize=11.0)
    ax2.legend(loc="upper right", frameon=False, fontsize=10.5)

    save_exact(fig, "n_v2_ch03_repetition_penalty.png")


# ============================================================================
# 图 4: n_v2_ch04_edge_cloud_tiers.png (4.2 节)
# 参数量 1.5B / 7B / 32B / 72B / 235B MoE 按 0.6N INT4 估算显存柱状阶梯图
# 标出手机 4GB、轻薄本 16GB、单卡工作站 48GB 三条容量红线
# ============================================================================
def build_ch04_edge_cloud_tiers():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.19, right=0.95, top=0.93, bottom=0.16)

    models = ["1.5B", "7B", "32B", "72B", "235B\nMoE"]
    params = np.array([1.5, 7.0, 32.0, 72.0, 235.0])
    vram = 0.6 * params  # 0.9, 4.2, 19.2, 43.2, 141.0 GB
    colors = [GREEN, GREEN, BLUE, BLUE, AMBER]

    style_ax(
        ax,
        xlabel="模型总参数档位（INT4 量化）",
        ylabel=r"估算显存需求 $\approx 0.6N$ (GB)",
        grid_axis="y",
        label_size=13.0,
        tick_size=11.5,
    )

    ax.set_yscale("log")
    x = np.arange(len(models))
    bars = ax.bar(x, vram, width=0.54, color=colors, edgecolor=INK, linewidth=1.0, zorder=3)

    # 三条硬件容量红线（标签置于左侧空白区）
    lines = [
        (4.0, "手机 4 GB"),
        (16.0, "轻薄本 16 GB"),
        (48.0, "单卡工作站 48 GB"),
    ]
    for y_val, lbl in lines:
        ax.axhline(y_val, color=RED, linestyle="--", linewidth=1.45, zorder=4)
        ax.text(
            -0.42, y_val * 1.13, lbl,
            fontsize=11.0, fontweight="bold", color=RED, ha="left", va="bottom",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
            zorder=5,
        )

    # 柱内/柱顶数值标定（高柱嵌于柱内防碰撞）
    inside_y = [None, 2.1, 9.8, 25.0, 82.0]
    for bar, val, iy in zip(bars, vram, inside_y):
        txt = f"{val:.1f}" if val < 100 else f"{val:.0f}"
        cx = bar.get_x() + bar.get_width() / 2.0
        if iy is None:
            ax.text(
                cx, val * 1.16, f"{txt} GB",
                fontsize=11.2, fontweight="bold", color=INK, ha="center", va="bottom",
                bbox=dict(boxstyle="round,pad=0.10", facecolor=BG_PAPER, edgecolor="none", alpha=0.88),
                zorder=5,
            )
        else:
            ax.text(
                cx, iy, f"{txt}\nGB",
                fontsize=10.8, fontweight="bold", color=BG_PAPER, ha="center", va="center",
                zorder=5,
            )

    # 云端多卡区域提示
    ax.text(4.48, 195, "需云端多卡集群", fontsize=11.2, fontweight="bold", color=AMBER, ha="right", va="center")

    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=11.5, fontweight="bold")
    ax.set_xlim(-0.55, 4.55)
    ax.set_ylim(0.45, 290)
    ax.set_yticks([1, 4, 16, 48, 150])
    ax.set_yticklabels(["1", "4", "16", "48", "150"], fontsize=11.5)
    ax.minorticks_off()

    save_exact(fig, "n_v2_ch04_edge_cloud_tiers.png")


# ============================================================================
# 图 5: n_v2_ch06_passk_gap.png (6.1 节)
# p = 0.3 时有核验器 Pass@k = 1 - (1-p)^k vs 无核验器盲猜水平线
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
        xlabel=r"独立抽样次数 $k$",
        ylabel="任务通过率 (%)",
        grid_axis="both",
        label_size=13.5,
        tick_size=11.5,
    )

    ax.axhline(100.0, color=SPINE, linestyle=":", linewidth=1.1, zorder=2)
    ax.fill_between(k, blind, passk, color=BLUE_TINT, alpha=0.90, zorder=2)

    ax.plot(k, passk, "-o", color=BLUE, linewidth=2.5, markersize=5.2,
            label=r"有核验器：$\mathrm{Pass}@k$", zorder=4)
    ax.plot(k, blind, "--", color=RED, linewidth=2.0,
            label=r"无核验器盲选：$p = 30\%$", zorder=3)

    # 关键点标注
    ax.scatter([4, 12], [passk[3], passk[11]], color=AMBER, s=46, zorder=5)
    ax.annotate(
        f"$k=4$ 达 {passk[3]:.1f}%",
        xy=(4, passk[3]), xytext=(5.5, 58.0),
        fontsize=11.8, fontweight="bold", color=AMBER, ha="left", va="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3),
        zorder=6,
    )
    ax.text(11.8, 93.0, f"{passk[11]:.1f}%", fontsize=11.5, fontweight="bold",
            color=BLUE, ha="right", va="top")

    ax.text(7.2, 46.0, "核验器兑现的\n指数增益区",
            fontsize=12.0, fontweight="bold", color=BLUE, ha="center", va="center")
    ax.text(7.2, 22.0, "缺少真值裁判时\n多抽也无法挑出正解",
            fontsize=11.2, fontweight="bold", color=RED, ha="center", va="center")

    ax.set_xlim(0.7, 12.4)
    ax.set_ylim(0, 108)
    ax.set_xticks([1, 2, 4, 6, 8, 10, 12])
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_yticklabels(["0%", "20%", "40%", "60%", "80%", "100%"], fontsize=11.0)
    ax.legend(loc="lower right", frameon=True, facecolor=BG_PAPER, edgecolor=GRID, fontsize=11.0)

    save_exact(fig, "n_v2_ch06_passk_gap.png")


# ============================================================================
# 图 6: n_v2_ch07_variance_circle.png (7.2 节)
# 单位圆第一象限几何图：sqrt(alpha_bar) 与 sqrt(1-alpha_bar) 满足勾股恒等式
# ============================================================================
def build_ch07_variance_circle():
    fig, ax = plt.subplots(figsize=(4.0, 5.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.19, right=0.96, top=0.94, bottom=0.14)

    style_ax(
        ax,
        xlabel=r"信号保留系数 $\sqrt{\bar{\alpha}_t}$",
        ylabel=r"噪声混合系数 $\sqrt{1 - \bar{\alpha}_t}$",
        grid_axis="both",
        label_size=13.0,
        tick_size=11.5,
    )
    ax.set_aspect("equal", adjustable="box")

    theta = np.linspace(0, np.pi / 2, 240)
    xc, yc = np.cos(theta), np.sin(theta)

    # 错用线性相加参考线 x + y = 1
    ax.plot([0, 1], [1, 0], color=RED, linestyle="--", linewidth=1.6, zorder=2)
    ax.scatter([0.5], [0.5], color=RED, s=30, zorder=4)
    ax.annotate(
        "若直接线性相加\n方差跌至 0.5",
        xy=(0.48, 0.50), xytext=(0.24, 0.56),
        fontsize=10.8, fontweight="bold", color=RED, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.9),
        zorder=5,
    )

    # 单位圆第一象限弧
    ax.plot(xc, yc, color=BLUE, linewidth=2.8, zorder=4)

    # 加噪方向弧箭头
    arc_arr = FancyArrowPatch(
        (0.95, 0.31), (0.31, 0.95),
        connectionstyle="arc3,rad=0.28",
        arrowstyle="->,head_width=4.5,head_length=6",
        color=BLUE_MID, linewidth=1.6, zorder=3
    )
    # 沿圆弧外侧用短弧标明方向
    th_a = np.linspace(0.20, 0.52, 40)
    ax.plot(1.06 * np.cos(th_a), 1.06 * np.sin(th_a), color=BLUE_MID, lw=1.5)
    ax.annotate("", xy=(1.06 * math.cos(0.55), 1.06 * math.sin(0.55)),
                xytext=(1.06 * math.cos(0.50), 1.06 * math.sin(0.50)),
                arrowprops=dict(arrowstyle="->", color=BLUE_MID, lw=1.6))
    ax.text(1.05, 0.45, "t 增大", fontsize=11.0, fontweight="bold", color=BLUE_MID, ha="center")

    # 中期示例点 alpha_bar = 0.64 -> (0.8, 0.6)
    px, py = 0.8, 0.6
    tri = Polygon([[0, 0], [px, 0], [px, py]], closed=True, facecolor=BLUE_TINT, edgecolor="none", alpha=0.85, zorder=1)
    ax.add_patch(tri)
    ax.plot([0, px], [0, py], color=AMBER, linewidth=2.2, zorder=4)
    ax.plot([px, px], [0, py], color=GREEN, linewidth=1.8, linestyle="-.", zorder=4)
    ax.plot([0, px], [0, 0], color=BLUE, linewidth=2.2, zorder=4)

    # 直角符号
    sq = 0.055
    ax.plot([px - sq, px - sq, px], [0, sq, sq], color=INK, linewidth=1.1, zorder=4)

    # 三个关键演进点
    ax.scatter([1.0, px, 0.0], [0.0, py, 1.0], color=[GREEN, AMBER, RED], s=[55, 65, 55], zorder=6)

    ax.text(0.42, 0.36, r"$r=1$", fontsize=12.0, fontweight="bold", color=AMBER, rotation=37, ha="center", va="center")
    ax.text(0.40, 0.045, "0.8", fontsize=11.5, fontweight="bold", color=BLUE, ha="center", va="bottom")
    ax.text(0.835, 0.28, "0.6", fontsize=11.5, fontweight="bold", color=GREEN, ha="left", va="center")

    ax.annotate(
        r"中期 $\bar{\alpha}_t = 0.64$" + "\n" + r"$(0.8,\,0.6)$",
        xy=(px, py), xytext=(0.79, 0.86),
        fontsize=11.5, fontweight="bold", color=AMBER, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax.annotate(
        r"$t=0$ 纯图" + "\n" + r"$(1,0)$",
        xy=(1.0, 0.02), xytext=(1.09, 0.21),
        fontsize=10.8, fontweight="bold", color=GREEN, ha="center", va="center",
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.12", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    ax.text(0.06, 1.04, r"终态纯噪 $(0,1)$", fontsize=11.2, fontweight="bold",
            color=RED, ha="left", va="bottom")

    # 下方/顶部留白区放置勾股恒等式说明（不画外框阴影）
    ax.text(
        0.59, 1.24,
        r"$(\sqrt{\bar{\alpha}_t})^2 + (\sqrt{1-\bar{\alpha}_t})^2 = 1 \;\Rightarrow\; \mathrm{Var}(x_t) = 1$",
        fontsize=11.8, fontweight="bold", color=BLUE, ha="center", va="center",
    )

    ax.set_xlim(-0.04, 1.26)
    ax.set_ylim(-0.04, 1.35)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])

    save_exact(fig, "n_v2_ch07_variance_circle.png")


if __name__ == "__main__":
    build_ch01_highdim_ortho()
    build_ch02_quad_vs_kv()
    build_ch03_repetition_penalty()
    build_ch04_edge_cloud_tiers()
    build_ch06_passk_gap()
    build_ch07_variance_circle()
    print("All 6 half-column diagrams generated successfully.")
