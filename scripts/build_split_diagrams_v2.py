# -*- coding: utf-8 -*-
"""
《AI学》下册 17 张独立拆分高清出版级图表生成脚本
- 复用 scripts/build_real_diagrams.py 的 HiResCanvas / style_ax / get_font / 色板常量
- 暖纸底 #FFFDF9 无缝融入，禁止纯白 #FFFFFF 补丁色块
- 移除所有 (a)/(b)/(c)/（a）/（b）/（c）子图前缀
- 放大印刷字号（Matplotlib 13–15pt，HiResCanvas 26–36px）与留白边距
"""

import sys
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_real_diagrams import (
    OUT_DIR,
    BG_PAPER,
    BG_WARM,
    INK,
    MUTED,
    SUBTLE,
    BORDER,
    AMBER,
    AMBER_MID,
    AMBER_TINT,
    AMBER_DEEP,
    BLUE,
    BLUE_MID,
    BLUE_TINT,
    BLUE_DEEP,
    SLATE_BLUE,
    SLATE_BLUE_MID,
    SLATE_BLUE_TINT,
    OCHRE_RED,
    OCHRE_RED_MID,
    OCHRE_RED_TINT,
    get_font,
    HiResCanvas,
    style_ax,
)

# 统一避免纯白 #FFFFFF 补丁；浅底一律用 BG_PAPER (#FFFDF9) 或暖调底色
INK_ON_DARK = BG_PAPER


def save_mpl_exact(fig, filename, target_w, target_h):
    """将 Matplotlib 图表精确保存为目标像素尺寸与 300 DPI 元数据的 RGB PNG（暖纸底 #FFFDF9）。"""
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=fig.get_dpi(), facecolor=BG_PAPER)
    plt.close(fig)
    with Image.open(out_path) as im:
        rgb = im.convert("RGB")
        if rgb.size != (target_w, target_h):
            rgb = rgb.resize((target_w, target_h), Image.Resampling.LANCZOS)
        rgb.save(out_path, format="PNG", dpi=(300, 300))
    return out_path


# ============================================================================
# 1. v2_fig01a_bpe_tokens.png (~1950x1160, wide)
# ============================================================================
def build_v2_fig01a():
    W, H = 1950, 1160
    c = HiResCanvas(W, H)

    c.text((64, 32), "BPE（字节对编码）子词色块切分与 Token ID 映射", font=get_font("bold", 35), fill=INK)

    def draw_token_chip(x0, y0, surface, tid_str, bg_c, border_c, txt_c=INK):
        f_surf = get_font("monobold" if surface.isascii() else "bold", 28)
        f_id = get_font("mono", 24)
        w1, _ = c.measure_text(surface, f_surf)
        w2, _ = c.measure_text(tid_str, f_id)
        w = max(w1, w2) + 46
        h = 104
        c.card((x0, y0, x0 + w, y0 + h), radius=12, fill=bg_c, outline=border_c, width=2.2)
        c.text((x0 + w / 2, y0 + 31), surface, font=f_surf, fill=txt_c, anchor="mm")
        c.line([(x0 + 10, y0 + 58), (x0 + w - 10, y0 + 58)], fill=border_c, width=1.4)
        c.text((x0 + w / 2, y0 + 81), tid_str, font=f_id, fill=MUTED, anchor="mm")
        return x0 + w + 18

    # 案例 1: strawberry
    c.card((64, 102, 1886, 422), radius=16, fill=BG_WARM, outline=BORDER, width=1.8)
    c.text((96, 128), "① 英文子词合并：为什么模型常算错 strawberry 里有几个 r ？",
           font=get_font("bold", 28), fill=AMBER)
    c.text((96, 232), "\"strawberry\" ─►", font=get_font("monobold", 28), fill=INK, anchor="lm")
    cx = 408
    cx = draw_token_chip(cx, 180, "str", "ID: 1182", BLUE_TINT, BLUE, BLUE)
    cx = draw_token_chip(cx, 180, "aw", "ID: 675", AMBER_TINT, AMBER, AMBER)
    cx = draw_token_chip(cx, 180, "berry", "ID: 15717", BG_PAPER, BLUE_MID, BLUE_DEEP)
    c.multiline(96, 308,
                "机理：模型输入层收到的是 [1182, 675, 15717] 三个原子整数，而非 10 个独立字母；若不展开拼写推理，难以直接“看穿”词元内部含几个 r。",
                get_font("reg", 26), 1756, fill=INK, line_gap=10)

    # 案例 2: 9.11 vs 9.9
    c.card((64, 448, 1886, 788), radius=16, fill=BLUE_TINT, outline=BLUE_MID, width=1.8)
    c.text((96, 474), "② 数字切分粒度错位：9.11 与 9.9 的子词表示非对称",
           font=get_font("bold", 28), fill=BLUE)

    c.text((96, 580), "\"9.11\" ─►", font=get_font("monobold", 28), fill=INK, anchor="lm")
    cx = 304
    cx = draw_token_chip(cx, 528, "9", "ID: 24", BG_PAPER, BLUE, INK)
    cx = draw_token_chip(cx, 528, ".", "ID: 13", "#EFECE4", MUTED, INK)
    cx = draw_token_chip(cx, 528, "11", "ID: 806", OCHRE_RED_TINT, OCHRE_RED, OCHRE_RED)

    c.text((960, 580), "\"9.9\" ─►", font=get_font("monobold", 28), fill=INK, anchor="lm")
    cx2 = 1150
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", BG_PAPER, BLUE, INK)
    cx2 = draw_token_chip(cx2, 528, ".", "ID: 13", "#EFECE4", MUTED, INK)
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", AMBER_TINT, AMBER, AMBER)

    c.multiline(96, 658,
                "机理：分词器常将两位数字 \"11\" 合并为单个词元（ID: 806），却将 \".9\" 切为单数字 \"9\"。受版本号（3.11 > 3.9）语料干扰，直觉易误判 9.11 > 9.9。",
                get_font("reg", 26), 1756, fill=INK, line_gap=10)

    # 案例 3: 中文词组编码
    c.card((64, 814, 1886, 1122), radius=16, fill=SLATE_BLUE_TINT, outline=BORDER, width=1.8)
    c.text((96, 840), "③ 中文高频词组整词编码：兼顾词表紧凑与压缩率",
           font=get_font("bold", 28), fill=BLUE_DEEP)
    c.text((96, 944), "「人工智能改变教育」─►", font=get_font("bold", 27), fill=INK, anchor="lm")
    cx3 = 440
    cx3 = draw_token_chip(cx3, 892, "人工智能", "ID: 104307", BG_PAPER, BLUE, BLUE)
    cx3 = draw_token_chip(cx3, 892, "改变", "ID: 100644", BG_PAPER, BLUE_MID, BLUE_DEEP)
    cx3 = draw_token_chip(cx3, 892, "教育", "ID: 100405", BG_PAPER, AMBER, AMBER)
    c.multiline(96, 1020,
                "优势：高频词占 1 个 Token 节省推理显存，生僻字自动回退至 UTF-8 字节级组合，彻底消灭 [UNK] 未知词。",
                get_font("reg", 26), 1756, fill=INK, line_gap=10)

    return c.save("v2_fig01a_bpe_tokens.png")


# ============================================================================
# 2. v2_fig01b_cosine_circle.png (~1200x1240, half)
# ============================================================================
def build_v2_fig01b():
    fig, ax = plt.subplots(figsize=(5.4545, 5.6363), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.04, right=0.96, top=0.90, bottom=0.04)
    ax.set_aspect("equal")
    ax.set_facecolor(BG_PAPER)

    fig.suptitle("单位向量内积 $\\cos\\theta$ 与欧氏弦长几何关系",
                 fontsize=15.0, fontweight="bold", color=INK, y=0.96)

    ang_full = np.linspace(-0.22 * np.pi, 0.72 * np.pi, 400)
    ax.plot(np.cos(ang_full), np.sin(ang_full), color="#A89F92", lw=2.0, linestyle="-")
    ang_rest = np.linspace(0.72 * np.pi, 1.78 * np.pi, 300)
    ax.plot(np.cos(ang_rest), np.sin(ang_rest), color="#DFDAD0", lw=1.3, linestyle="--")

    ax.axhline(0, color="#968D80", lw=1.2)
    ax.plot([0, 0], [-0.26, 1.15], color="#968D80", lw=1.2)
    ax.plot(0, 0, "o", color=INK, markersize=6.5, zorder=6)
    ax.text(-0.06, -0.06, "$O(0,0)$", fontsize=13.0, color=INK, ha="right", va="top")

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
    ax.text(vx / 2 + 0.16, -0.14, r"投影内积 $u^\top v = \cos\theta$",
            fontsize=13.0, color=AMBER, ha="center", fontweight="bold")
    ax.text(vx - 0.04, vy / 2, r"$\sin\theta$", fontsize=13.5, color=MUTED, ha="right", va="center")

    ax.plot([ux, vx], [uy, vy], color=OCHRE_RED, lw=3.2, zorder=5)
    mid_cx, mid_cy = (ux + vx) / 2, (uy + vy) / 2
    ax.annotate(r"欧氏弦长 $\|u-v\|_2$" + "\n" + r"$=\sqrt{2(1-\cos\theta)}$",
                xy=(mid_cx, mid_cy), xytext=(0.94, 0.44),
                fontsize=12.8, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.28", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.2),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))

    arc_t = np.linspace(0, theta, 80)
    r_arc = 0.28
    ax.plot(r_arc * np.cos(arc_t), r_arc * np.sin(arc_t), color=AMBER, lw=2.2)
    ax.text(0.36 * np.cos(theta / 2), 0.36 * np.sin(theta / 2), r"$\theta$",
            fontsize=14.5, color=AMBER, fontweight="bold")

    ax.text(1.04, -0.06, r"$u=(1,0)$" + "\n" + r"$\|u\|_2=1$",
            fontsize=12.8, color=BLUE_DEEP, fontweight="bold", va="top", ha="left")
    ax.text(vx + 0.04, vy + 0.05, r"$v=(\cos\theta,\sin\theta)$" + "\n" + r"$\|v\|_2=1$",
            fontsize=12.8, color=BLUE, fontweight="bold", va="bottom", ha="left")

    ax.text(-0.46, 1.46,
            r"$\|u-v\|_2^2 = \|u\|_2^2 + \|v\|_2^2 - 2u^\top v = 2(1-\cos\theta)$" + "\n"
            + r"余弦相似度最大化 $\Longleftrightarrow$ 欧氏弦长距离最小化",
            fontsize=12.6, color=INK, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.32", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2))

    ax.set_xlim(-0.52, 1.68)
    ax.set_ylim(-0.28, 1.54)
    ax.axis("off")

    return save_mpl_exact(fig, "v2_fig01b_cosine_circle.png", 1200, 1240)


# ============================================================================
# 3. v2_fig02a_causal_mask.png (~1200x1220, half)
# ============================================================================
def build_v2_fig02a():
    fig, ax_m = plt.subplots(figsize=(5.4545, 5.5454), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.17, right=0.95, top=0.88, bottom=0.12)

    tokens = ["求", "二", "次", "函", "数", "根"]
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
    ax_m.set_title("6×6 自回归因果注意力权重 $A_{ij}$（行和为 1）",
                   fontsize=14.5, fontweight="bold", pad=12, color=INK)

    for i in range(6):
        for j in range(6):
            if j <= i:
                val = mat[i, j]
                tc = INK_ON_DARK if val >= 0.44 else INK
                ax_m.text(j, i, f"{val:.2f}", ha="center", va="center",
                          fontsize=12.8, fontweight="bold", color=tc)
            elif not (i == 1 and j >= 2):
                ax_m.text(j, i, r"$-\infty$", ha="center", va="center",
                          fontsize=12.8, color=MUTED)
        ax_m.text(5.68, i, "∑=1.0", ha="left", va="center",
                  fontsize=12.4, fontweight="bold", color=BLUE)

    ax_m.set_xticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.set_yticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.grid(which="minor", color=BG_PAPER, linestyle="-", linewidth=2.0)
    ax_m.tick_params(which="minor", bottom=False, left=False)

    ax_m.set_xticks(range(6))
    ax_m.set_xticklabels([f"$k_{j+1}$\n「{t}」" for j, t in enumerate(tokens)], fontsize=12.8)
    ax_m.set_yticks(range(6))
    ax_m.set_yticklabels([f"$q_{i+1}$「{t}」" for i, t in enumerate(tokens)], fontsize=12.8)
    ax_m.set_xlim(-0.5, 6.75)
    ax_m.spines["right"].set_visible(False)
    ax_m.spines["top"].set_visible(False)
    ax_m.spines["left"].set_color("#968D80")
    ax_m.spines["bottom"].set_color("#968D80")

    ax_m.text(3.52, 1.00, "上三角因果屏蔽区\n(严禁偷看未来词元)", ha="center", va="center",
              fontsize=12.6, fontweight="bold", color=OCHRE_RED, zorder=6,
              bbox=dict(boxstyle="round,pad=0.32", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.3, alpha=1.0))

    return save_mpl_exact(fig, "v2_fig02a_causal_mask.png", 1200, 1220)


# ============================================================================
# 4. v2_fig02b_kv_cache_mla.png (~1950x1150, wide)
# ============================================================================
def build_v2_fig02b():
    W, H = 1950, 1150
    c = HiResCanvas(W, H)

    c.text((64, 32), "MHA、GQA 与 DeepSeek MLA 键值缓存压缩对比",
           font=get_font("bold", 35), fill=INK)

    # 左半区：三代 KV 缓存结构对比（暖纸融底卡片）
    c.card((64, 108, 1000, 740), radius=16, fill=BG_WARM, outline=BORDER, width=1.8)
    c.text((96, 136), "缓存机制结构演进（每层每词元）", font=get_font("bold", 28), fill=INK)

    rows = [
        (216, "标准 MHA", "独立缓存全部 128 头 (Kₜ, Vₜ)", 8, OCHRE_RED_MID, OCHRE_RED),
        (388, "分组 GQA-8", "每 16 个查询头共享 1 组 (Kₜ, Vₜ)", 4, AMBER_MID, AMBER),
        (560, "DeepSeek MLA", "低秩投影为单潜向量 cₜ^(KV) ∈ ℝ⁵¹²", 1, BLUE, BLUE_DEEP),
    ]
    for ry, rname, rdesc, n_blk, bcol, tcol in rows:
        c.card((92, ry, 972, ry + 144), radius=12, fill=BG_PAPER, outline=BORDER, width=1.5)
        c.text((118, ry + 42), rname, font=get_font("bold", 27), fill=tcol, anchor="lm")
        c.text((118, ry + 98), rdesc, font=get_font("reg", 24), fill=MUTED, anchor="lm")
        # 右侧滑块示意
        bx0 = 590
        if n_blk > 1:
            bw = 34 if n_blk == 8 else 56
            gap = 9 if n_blk == 8 else 14
            for bi in range(n_blk):
                x_b = bx0 + bi * (bw + gap)
                c.card((x_b, ry + 34, x_b + bw, ry + 110), radius=7, fill=bcol, outline=INK, width=1.4)
        else:
            c.card((bx0, ry + 34, bx0 + 186, ry + 110), radius=10, fill=bcol, outline=BLUE_DEEP, width=1.8)
            c.text((bx0 + 93, ry + 72), "潜向量 cₜ^(KV)", font=get_font("bold", 24), fill=INK_ON_DARK, anchor="mm")

    # 左下角工程结论卡片
    c.card((64, 768, 1000, 1094), radius=16, fill=BLUE_TINT, outline=BLUE_MID, width=1.8)
    c.pill((240, 816), "为什么 MLA 能省 98.2% 显存？", font=get_font("bold", 25), fill=BLUE, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.multiline(96, 872,
                "• 数学解耦：通过低秩压缩矩阵将海量 KV 投影到 512 维潜空间 cₜ^(KV)，推理时仅缓存潜向量本身，计算注意力时再利用矩阵结合律吸收。\n"
                "• 工程收益：在 128K 长上下文高并发场景下，单请求 KV 缓存体积缩减为 MHA 的 1.76%（压缩 56.9 倍），大幅抬高单卡批处理上限。",
                get_font("reg", 25), 872, fill=INK, line_gap=11)

    # 右半区：对数坐标柱状图
    fig, ax_b = plt.subplots(figsize=(4.50, 4.95), dpi=200, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.22, right=0.94, top=0.90, bottom=0.16)

    methods = ["标准 MHA\n(128组 KV)", "分组 GQA-8\n(8组共享)", "MLA\n(低秩 $c_t^{KV}$)"]
    kv_kb = [3904, 244, 68.6]
    cols_kv = [OCHRE_RED, AMBER, BLUE]
    xp = np.arange(3)

    bars = ax_b.bar(xp, kv_kb, width=0.44, color=cols_kv, edgecolor=INK, lw=1.2)
    style_ax(ax_b,
             title="单词元 KV 缓存占用（对数刻度）",
             ylabel="KV 缓存 (KB / 词元)",
             grid_axis="y",
             title_size=14.2, label_size=13.5, tick_size=12.5)
    ax_b.set_yscale("log")
    ax_b.set_xlim(-0.68, 2.65)
    ax_b.set_ylim(20, 18000)
    ax_b.set_xticks(xp)
    ax_b.set_xticklabels(methods, fontsize=12.0, fontweight="bold")
    ax_b.set_yticks([50, 250, 1000, 4000])
    ax_b.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())

    ann_kv = ["3904 KB\n(100% 基准)", "244 KB\n(占 6.25%)", "68.6 KB\n(省 98.2%!)"]
    for b, v, an in zip(bars, kv_kb, ann_kv):
        ax_b.text(b.get_x() + b.get_width() / 2, v * 1.24, an, ha="center", va="bottom",
                  fontsize=12.5, fontweight="bold", color=BLUE if "98.2%" in an else INK)

    # 压缩倍率指引箭头
    ax_b.annotate("", xy=(2.0, 185), xytext=(0.0, 3904),
                  arrowprops=dict(arrowstyle="->", color=BLUE_DEEP, lw=1.8, linestyle="--",
                                  connectionstyle="arc3,rad=-0.22"))
    ax_b.text(1.18, 1280, "降幅 56.9×\n(省 98.2%)", ha="center", va="center",
              fontsize=12.5, fontweight="bold", color=BLUE_DEEP,
              bbox=dict(boxstyle="round,pad=0.26", facecolor=BLUE_TINT, edgecolor=BLUE, lw=1.1))

    c.paste_mpl(fig, pos=(1020, 106), dpi=200)
    return c.save("v2_fig02b_kv_cache_mla.png")


# ============================================================================
# 5. v2_fig03a_softmax_temp.png (~1200x1260, half)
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
    b_low  = ax1.bar(x - w, p_low * 100,  width=w, color=OCHRE_RED, edgecolor=INK, lw=1.0, label=r"低温 $T=0.3$（尖锐贪心）")
    b_norm = ax1.bar(x,     p_norm * 100, width=w, color=BLUE,      edgecolor=INK, lw=1.0, label=r"常温 $T=1.0$（基准分布）")
    b_high = ax1.bar(x + w, p_high * 100, width=w, color=AMBER,     edgecolor=INK, lw=1.0, label=r"高温 $T=2.5$（平坦发散）")

    style_ax(ax1,
             title=r"得分 $z=(4, 3, 2, 1, 0.5)$ 经温度缩放后概率",
             xlabel="按原始得分降序排列的候选词元",
             ylabel="归一化采样概率 (%)",
             grid_axis="y",
             title_size=14.5, label_size=13.5, tick_size=12.5)

    ax1.text(b_low[0].get_x() + w / 2, p_low[0] * 100 + 2.2, f"{p_low[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=12.2, fontweight="bold", color=OCHRE_RED)
    ax1.text(b_norm[0].get_x() + w / 2 + 0.21, p_norm[0] * 100 + 2.5, f"{p_norm[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=12.2, fontweight="bold", color=BLUE)
    ax1.text(b_high[0].get_x() + w / 2 + 0.21, p_high[0] * 100 + 2.5, f"{p_high[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=12.2, fontweight="bold", color=AMBER)

    ax1.text(b_norm[1].get_x() + w / 2 + 0.02, p_norm[1] * 100 + 2.5, f"{p_norm[1]*100:.1f}%",
             ha="center", va="bottom", fontsize=12.2, fontweight="bold", color=BLUE)
    ax1.text(b_high[2].get_x() + w / 2 + 0.08, p_high[2] * 100 + 2.5, f"{p_high[2]*100:.1f}%",
             ha="center", va="bottom", fontsize=12.2, fontweight="bold", color=AMBER)

    ax1.set_xticks(x)
    ax1.set_xticklabels(tok_names, fontsize=12.5)
    ax1.set_ylim(0, 114)
    ax1.legend(loc="upper right", fontsize=12.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig03a_softmax_temp.png", 1200, 1260)


# ============================================================================
# 6. v2_fig03b_topp_nucleus.png (~1200x1260, half)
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
            label="单词元概率 $p_i$ (T=1.0)")
    ax2.plot(x, cum_p, "-o", color=AMBER, linewidth=2.8, markersize=7.2, zorder=5,
             label=r"累积概率 $\sum_{j\leq i} p_j$")
    ax2.axhline(90.0, color=OCHRE_RED, linestyle="--", linewidth=2.0, zorder=4, label=r"核采样阈值 $p=90\%$")

    ax2.axvline(2.5, color=OCHRE_RED, linestyle=":", linewidth=2.0)
    ax2.axvspan(2.5, 4.58, color="#EFECE5", alpha=0.80, zorder=0)

    for xi, cp in zip(x, cum_p):
        x_off = -0.10 if xi == 0 else 0.0
        ax2.text(xi + x_off, cp + 3.6, f"{cp:.1f}%", ha="center", va="bottom",
                 fontsize=12.4, fontweight="bold", color=AMBER)

    ax2.annotate("保留核集合 $V^{(0.90)}$\n$\\{w_1,w_2,w_3\\}$ 达 94.9%",
                 xy=(2.0, 94.9), xytext=(0.68, 43.0),
                 fontsize=12.5, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor=BLUE_TINT, edgecolor=BLUE, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))

    ax2.text(3.56, 62.0, "截断丢弃区\n剔除长尾防脱轨",
             ha="center", va="center", fontsize=12.4, fontweight="bold", color=OCHRE_RED,
             bbox=dict(boxstyle="round,pad=0.28", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.2))

    style_ax(ax2,
             title=r"$T=1.0$ 时 Top-$p=0.90$ 核采样截断",
             xlabel="候选词元（按概率降序累加）",
             ylabel="概率 / 累积概率 (%)",
             grid_axis="y",
             title_size=14.8, label_size=13.5, tick_size=12.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"$w_{i+1}$" for i in range(5)], fontsize=13.2)
    ax2.set_xlim(-0.56, 4.62)
    ax2.set_ylim(0, 118)
    ax2.legend(loc="center right", bbox_to_anchor=(0.985, 0.23), fontsize=11.0,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig03b_topp_nucleus.png", 1200, 1260)


# ============================================================================
# 7. v2_fig04a_chinchilla_law.png (~1200x1260, half)
# ============================================================================
def build_v2_fig04a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.16, right=0.95, top=0.89, bottom=0.14)

    C = np.logspace(18, 25, 300)
    L0_irr = 1.69
    A_coef, alpha_exp = 98.0, 0.083
    L_opt = L0_irr + A_coef * (C ** (-alpha_exp))

    style_ax(ax1,
             title=r"Chinchilla 缩放律 $L^*(C) = L_0 + A\cdot C^{-\alpha}$",
             xlabel=r"预训练总算力预算 $C \approx 6ND$（FLOPs）",
             ylabel=r"测试集交叉熵损失 $L(C)$（nats/token）",
             title_size=14.6, label_size=13.2, tick_size=12.2)

    ax1.set_xscale("log")
    ax1.set_yscale("log")

    for c_tan in [1e19, 2e20, 4e21, 8e22]:
        c_seg = np.logspace(np.log10(c_tan) - 0.85, np.log10(c_tan) + 1.05, 80)
        l_tan = L0_irr + A_coef * (c_tan ** (-alpha_exp))
        quad_pen = 0.28 * (np.log10(c_seg / c_tan) ** 2)
        ax1.plot(c_seg, l_tan + quad_pen, color="#AABCC9", lw=1.7, linestyle="-", zorder=2)

    ax1.plot([], [], color="#AABCC9", lw=2.0, label="固定模型规模训练轨迹")
    ax1.plot(C, L_opt, color=BLUE, lw=3.2, zorder=4, label=r"算力最优前沿 $L^*(C)$")
    ax1.axhline(L0_irr, color=OCHRE_RED, linestyle="--", lw=2.0, zorder=3, label=r"不可约熵底线 $L_0 \approx 1.69$")

    ax1.set_xlim(1e18, 1e25)
    ax1.set_ylim(1.50, 6.2)
    ax1.set_yticks([1.7, 2.0, 2.5, 3.0, 4.0, 5.0])
    ax1.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())

    y_at_arrow = L0_irr + A_coef * ((2e23) ** (-alpha_exp))
    ax1.annotate("收益递减但持续逼近\n自然语言熵底线 $L_0$",
                 xy=(2e23, y_at_arrow), xytext=(6e18, 2.08),
                 fontsize=12.4, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))
    ax1.legend(loc="upper right", fontsize=12.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig04a_chinchilla_law.png", 1200, 1260)


# ============================================================================
# 8. v2_fig04b_gpu_roofline.png (~1950x1160, wide)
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
             title="GPU Roofline 性能屋顶模型：Prefill 算力墙 vs Decode 带宽墙",
             xlabel="算术强度 $I$ = 计算量 / 显存访存量（FLOPs / Byte）",
             ylabel="实际可达计算吞吐量（TFLOPS）",
             title_size=15.0, label_size=13.5, tick_size=12.5)

    ax2.set_xscale("log")
    ax2.set_yscale("log")

    mask_mem = I_vals <= i_ridge
    mask_cmp = I_vals >= i_ridge

    ax2.fill_between(I_vals[mask_mem], 1.5, perf_roof[mask_mem], color=OCHRE_RED_TINT, alpha=0.82)
    ax2.fill_between(I_vals[mask_cmp], 1.5, perf_roof[mask_cmp], color=BLUE_TINT, alpha=0.82)
    ax2.plot(I_vals[mask_mem], perf_roof[mask_mem], color=OCHRE_RED, lw=3.4, label="显存带宽墙 (Memory-Bound)")
    ax2.plot(I_vals[mask_cmp], perf_roof[mask_cmp], color=BLUE, lw=3.4, label="峰值算力墙 (Compute-Bound)")
    ax2.axvline(i_ridge, color=AMBER, linestyle="--", lw=1.9)
    ax2.text(i_ridge * 0.85, 3.2, f"屋脊拐点 $I^*\\approx {i_ridge:.0f}$ FLOPs/B",
             ha="right", va="bottom", fontsize=12.8, fontweight="bold", color=AMBER)

    i_dec, p_dec = 2.4, 2.4 * bw_tbs * 0.78
    i_pre, p_pre = 560.0, peak_tflops * 0.82
    ax2.plot(i_dec, p_dec, "o", color=OCHRE_RED, markersize=10.0, markeredgecolor=INK, zorder=6)
    ax2.plot(i_pre, p_pre, "s", color=BLUE, markersize=10.0, markeredgecolor=INK, zorder=6)

    ax2.annotate("Decode 逐词生成（batch = 1）\n每吐 1 词须搬运全套权重 + KV 缓存\n→ 受显存带宽锁定 $t_{\\mathrm{TPOT}}$ 下界!",
                 xy=(i_dec, p_dec), xytext=(0.75, 58.0),
                 fontsize=12.5, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.30", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.6))

    ax2.annotate("Prefill 并行预填充\n长输入大矩阵乘算术强度极高\n→ 顶住峰值算力天花板（决定 $t_{\\mathrm{TTFT}}$）",
                 xy=(i_pre, p_pre), xytext=(46.0, 40.0),
                 fontsize=12.5, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.30", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))

    ax2.set_xlim(0.5, 1800)
    ax2.set_ylim(2.0, 3200)
    ax2.legend(loc="upper left", fontsize=12.4, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig04b_gpu_roofline.png", 1950, 1160)


# ============================================================================
# 9. v2_fig05a_rlhf_vs_dpo.png (~1950x1200, wide)
# ============================================================================
def build_v2_fig05a():
    W, H = 1950, 1200
    c = HiResCanvas(W, H)

    c.text((64, 32), "经典三阶段 RLHF 管线 vs 直接偏好优化（DPO）",
           font=get_font("bold", 35), fill=INK)

    # 上泳道：RLHF 三阶段管线
    c.card((64, 108, 1886, 624), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((292, 152), "路线一：经典 RLHF 强化学习", font=get_font("bold", 26),
           fill=AMBER, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.text((1852, 152), "显存开销高 · 需四模型协同与在线采样调优",
           font=get_font("bold", 25), fill=MUTED, anchor="rm")

    c.card((92, 214, 520, 380), radius=12, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((306, 258), "① SFT 监督微调", font=get_font("bold", 26), fill=BLUE, anchor="mm")
    c.text((306, 304), "高质量示范问答精调", font=get_font("reg", 24), fill=INK, anchor="mm")
    c.text((306, 348), "初始策略 π_ref", font=get_font("mono", 24), fill=MUTED, anchor="mm")

    c.card((592, 214, 1110, 380), radius=12, fill=BG_PAPER, outline=AMBER, width=2.0)
    c.text((851, 258), "② 显式奖励模型 RM", font=get_font("bold", 26), fill=AMBER, anchor="mm")
    c.text((851, 304), "人类盲评排序 (y_w ≻ y_l)", font=get_font("reg", 24), fill=INK, anchor="mm")
    c.text((851, 348), "拟合标量打分器 r_φ(x,y)", font=get_font("mono", 24), fill=MUTED, anchor="mm")

    c.card((1182, 214, 1854, 380), radius=12, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((1518, 258), "③ PPO 在线强化学习", font=get_font("bold", 26), fill=OCHRE_RED, anchor="mm")
    c.text((1518, 304), "在线采样 → RM 打分 → KL 散度约束", font=get_font("reg", 24), fill=INK, anchor="mm")
    c.text((1518, 348), "max E[r_φ] - β·D_KL(π_θ || π_ref)", font=get_font("mono", 23), fill=OCHRE_RED, anchor="mm")

    c.arrow((522, 297), (588, 297), fill=AMBER, width=3.6)
    c.arrow((1112, 297), (1178, 297), fill=OCHRE_RED, width=3.6)

    c.card((92, 410, 1854, 596), radius=12, fill=BG_PAPER, outline=BORDER, width=1.6)
    c.multiline(122, 434,
                "• 系统负担：PPO 阶段须在显存中同时驻留策略、价值、参考、奖励四个大模型，调度链路长且超参敏感。\n"
                "• 奖励黑客（Reward Hacking）：若独立 RM 存在“偏爱长文或顺耳奉承”的偏差，在线探索极易钻漏洞将其放大。",
                get_font("reg", 25), 1700, fill=INK, line_gap=12)

    # 下泳道：DPO
    c.card((64, 656, 1886, 1162), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.pill((292, 700), "路线二：DPO 直接偏好优化", font=get_font("bold", 26),
           fill=BLUE, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.text((1852, 700), "省去独立 RM 与 PPO · 闭式概率比稳定训练",
           font=get_font("bold", 25), fill=BLUE, anchor="rm")

    c.card((92, 762, 540, 932), radius=12, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((316, 806), "π_ref + 静态偏好对", font=get_font("bold", 26), fill=BLUE, anchor="mm")
    c.text((316, 852), "同一批成对偏好样本", font=get_font("reg", 24), fill=INK, anchor="mm")
    c.text((316, 896), "(x, y_win, y_lose)", font=get_font("mono", 24), fill=MUTED, anchor="mm")

    c.card((614, 762, 1420, 932), radius=12, fill=BG_PAPER, outline=BLUE, width=2.2)
    c.text((1017, 806), "DPO 闭式概率比损失（无需独立奖励模型!）", font=get_font("bold", 26), fill=BLUE, anchor="mm")
    c.text((1017, 852), "直接拉高胜出回复相对概率，压低落败回复概率", font=get_font("reg", 24), fill=INK, anchor="mm")
    c.text((1017, 896), "-log σ(β·log(π_θ/π_ref)(y_w) - β·log(π_θ/π_ref)(y_l))",
           font=get_font("mono", 23), fill=BLUE_DEEP, anchor="mm")

    c.card((1494, 762, 1854, 932), radius=12, fill=BLUE, outline=BLUE_DEEP, width=2.0)
    c.text((1674, 824), "对齐后策略", font=get_font("bold", 27), fill=INK_ON_DARK, anchor="mm")
    c.text((1674, 874), "π_θ (高效稳定收敛)", font=get_font("monobold", 24), fill="#DCECF6", anchor="mm")

    c.arrow((542, 847), (610, 847), fill=BLUE, width=3.6)
    c.arrow((1422, 847), (1490, 847), fill=BLUE, width=3.6)

    c.card((92, 962, 1854, 1134), radius=12, fill=BG_PAPER, outline=BLUE_MID, width=1.6)
    c.multiline(122, 986,
                "• 数学洞见：利用带 KL 约束的最优策略与奖励解析映射，将强化学习化简为纯监督式的二元对数似然优化。\n"
                "• 共同盲区：无论 RLHF 还是 DPO，若偏好标注本身偏爱“顺耳迎合”，模型都会把谄媚偏置 r 写进参数。",
                get_font("reg", 25), 1700, fill=INK, line_gap=12)

    return c.save("v2_fig05a_rlhf_vs_dpo.png")


# ============================================================================
# 10. v2_fig05b_sycophancy_phase.png (~1200x1240, half)
# ============================================================================
def build_v2_fig05b():
    fig, ax = plt.subplots(figsize=(5.4545, 5.6363), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.17, right=0.95, top=0.89, bottom=0.14)

    dq = np.linspace(0, 5.0, 200)
    r_line = dq  # 临界线 r = Δ_Q (即 βΔs = αΔt)

    ax.fill_between(dq, r_line, 5.0, color=OCHRE_RED_TINT, alpha=0.92)
    ax.fill_between(dq, 0.0, r_line, color=BLUE_TINT, alpha=0.92)
    ax.plot(dq, r_line, color=INK, lw=2.8, linestyle="--",
            label=r"临界线 $r = \Delta_Q\;(\beta\Delta s = \alpha\Delta t)$")

    ax.plot(1.15, 3.25, "o", color=OCHRE_RED, markersize=9.5, markeredgecolor=INK, zorder=6)
    ax.annotate("样本 A：附和错误前提\n($\\Delta_Q=1.15,\\;r=3.25$)\n$\\Rightarrow$ 顺耳迎合胜出",
                xy=(1.15, 3.25), xytext=(0.18, 3.85),
                fontsize=12.4, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))

    ax.plot(3.85, 0.95, "s", color=BLUE, markersize=9.5, markeredgecolor=INK, zorder=6)
    ax.annotate("样本 B：指出计算硬伤\n($\\Delta_Q=3.85,\\;r=0.95$)\n$\\Rightarrow$ 事实守真胜出",
                xy=(3.85, 0.95), xytext=(1.70, 0.16),
                fontsize=12.4, fontweight="bold", color=BLUE,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.2),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))

    ax.text(1.55, 2.35, "谄媚反超区\n$r > \\Delta_Q$\n($\\beta\\Delta s > \\alpha\\Delta t$)",
            fontsize=13.0, fontweight="bold", color=OCHRE_RED, ha="center", va="center")
    ax.text(3.75, 2.18, "诚实守真区\n$r < \\Delta_Q$\n($\\beta\\Delta s < \\alpha\\Delta t$)",
            fontsize=13.0, fontweight="bold", color=BLUE, ha="center", va="center")

    style_ax(ax,
             title=r"定理 5.1：谄媚反超平面相图（$\beta\Delta s$ vs $\alpha\Delta t$）",
             xlabel=r"事实客观分差 $\Delta_Q = Q(y_{\mathrm{true}})-Q(y_{\mathrm{syco}})\;(\alpha\Delta t)$",
             ylabel=r"顺耳迎合偏置 $r\;(\beta\Delta s)$",
             title_size=14.4, label_size=13.0, tick_size=12.2)
    ax.set_xlim(0, 5.0)
    ax.set_ylim(0, 5.0)
    ax.legend(loc="upper center", bbox_to_anchor=(0.56, 0.98), fontsize=11.6,
              frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig05b_sycophancy_phase.png", 1200, 1240)


# ============================================================================
# 11. v2_fig06a_passk_curves.png (~1200x1260, half)
# ============================================================================
def build_v2_fig06a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    k = np.arange(1, 17)
    specs_p = [
        (0.60, BLUE,     "-s", r"单次成功率 $p = 0.60$（较易）"),
        (0.35, BLUE_MID, "-o", r"单次成功率 $p = 0.35$（中等）"),
        (0.15, AMBER,    "-^", r"单次成功率 $p = 0.15$（高难）"),
    ]

    style_ax(ax1,
             title=r"有核验抽样 $\mathrm{Pass}@k = 1 - (1-p)^k$",
             xlabel=r"独立并行抽样次数 $k$（1 ～ 16 次）",
             ylabel=r"至少命中一次正确解概率 $\mathrm{Pass}@k$",
             title_size=14.8, label_size=13.5, tick_size=12.5)

    for pv, col, mk, lbl in specs_p:
        pk = 1.0 - (1.0 - pv) ** k
        ax1.plot(k, pk, mk, color=col, lw=2.7, markersize=6.4, label=lbl)

    val_16 = 1.0 - (1.0 - 0.15) ** 16
    ax1.annotate(f"$k=16$ 跃升至 {val_16*100:.1f}%\n(较单次提升逾 6 倍)",
                 xy=(16, val_16), xytext=(8.5, 0.56),
                 fontsize=12.4, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.6))

    ax1.text(8.8, 0.08, "前提：配备单测/形式化核验器\n能从 $k$ 个候选中精准筛出正解",
             fontsize=12.0, color=INK, ha="center",
             bbox=dict(boxstyle="round,pad=0.28", facecolor=BG_PAPER, edgecolor=BORDER, lw=1.1))

    ax1.set_xticks([1, 2, 4, 6, 8, 10, 12, 14, 16])
    ax1.set_xlim(0.4, 16.7)
    ax1.set_ylim(0, 1.08)
    ax1.legend(loc="lower right", bbox_to_anchor=(0.99, 0.21), fontsize=12.0,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig06a_passk_curves.png", 1200, 1260)


# ============================================================================
# 12. v2_fig06b_majority_cubic.png (~1200x1260, half)
# ============================================================================
def build_v2_fig06b():
    fig, ax2 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    p = np.linspace(0, 1, 400)
    p_maj = (p ** 2) * (3.0 - 2.0 * p)

    style_ax(ax2,
             title=r"定理 6.2：三模型多数表决 $P_{\mathrm{maj}}(p)=3p^2-2p^3$",
             xlabel=r"单模型独立准确率 $p \in [0, 1]$",
             ylabel=r"多数表决系统准确率 $P_{\mathrm{maj}}(p)$",
             title_size=14.4, label_size=13.5, tick_size=12.5)

    mask_bad  = p <= 0.5
    mask_good = p >= 0.5
    ax2.fill_between(p[mask_bad],  p_maj[mask_bad],  p[mask_bad],  color=OCHRE_RED_TINT, alpha=0.92,
                     label=r"劣化区 ($p<0.5 \Rightarrow P_{\mathrm{maj}}<p$)")
    ax2.fill_between(p[mask_good], p[mask_good], p_maj[mask_good], color=BLUE_TINT,  alpha=0.92,
                     label=r"增益区 ($p>0.5 \Rightarrow P_{\mathrm{maj}}>p$)")

    ax2.plot(p, p, "--", color=MUTED, lw=2.2, label=r"单模型基准线 $y = p$")
    ax2.plot(p, p_maj, "-", color=BLUE, lw=3.2, label=r"三模型表决 $3p^2-2p^3$")

    for px_i, py_i in [(0.0, 0.0), (0.5, 0.5), (1.0, 1.0)]:
        ax2.plot(px_i, py_i, "o", color=OCHRE_RED if px_i == 0.5 else INK,
                 markersize=9.0 if px_i == 0.5 else 6.0, zorder=6)

    ax2.axvline(0.5, color=OCHRE_RED, linestyle=":", lw=1.8)
    ax2.annotate("临界分岔 $(0.5, 0.5)$\n低于五成越投越错!",
                 xy=(0.5, 0.5), xytext=(0.03, 0.62),
                 fontsize=12.4, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))

    ax2.annotate("劣化区 ($P_{\\mathrm{maj}} < p$)",
                 xy=(0.25, 0.19), xytext=(0.54, 0.05),
                 fontsize=12.2, fontweight="bold", color=OCHRE_RED,
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))
    ax2.annotate("增益区 ($P_{\\mathrm{maj}} > p$)",
                 xy=(0.75, 0.81), xytext=(0.04, 0.90),
                 fontsize=12.2, fontweight="bold", color=BLUE,
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))

    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 1.06)
    ax2.legend(loc="lower right", bbox_to_anchor=(0.985, 0.16), fontsize=10.5,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig06b_majority_cubic.png", 1200, 1260)


# ============================================================================
# 13. v2_fig07a_vit_patch_pool.png (~1200x1320, half)
# ============================================================================
def build_v2_fig07a():
    W, H = 1200, 1320
    c = HiResCanvas(W, H)

    c.text((600, 50), "2×2 图像块颠倒反例（无位置编码时池化恒等）",
           font=get_font("bold", 34), fill=INK, anchor="mm")

    def draw_patch_grid(gx, gy, label_top, patches_2x2):
        # 网格 396x316 px，单块 190x150 px
        c.text((gx + 198, gy - 36), label_top, font=get_font("bold", 26), fill=INK, anchor="mm")
        c.card((gx - 8, gy - 8, gx + 404, gy + 324), radius=14, fill=BG_PAPER, outline=INK, width=2.2)
        for r in range(2):
            for col in range(2):
                px0 = gx + col * 206
                py0 = gy + r * 166
                p_name, p_vec, p_bg, p_fg = patches_2x2[r][col]
                c.card((px0, py0, px0 + 190, py0 + 150), radius=10, fill=p_bg, outline=p_fg, width=1.8)
                c.text((px0 + 95, py0 + 48), p_name, font=get_font("bold", 26), fill=p_fg, anchor="mm")
                c.text((px0 + 95, py0 + 104), p_vec, font=get_font("mono", 24), fill=INK, anchor="mm")

    sky_p   = ("◆ 蓝天", "f₁=[.9,.1]", BLUE_TINT, BLUE)
    bird_p  = ("▲ 飞鸟", "f₂=[.7,.3]", AMBER_TINT, AMBER)
    grass_p = ("■ 草地", "f₃=[.1,.8]", "#EFECE3", MUTED)
    water_p = ("● 流水", "f₄=[.3,.8]", "#E1ECF3", BLUE_DEEP)

    draw_patch_grid(92, 146, "原图 I_A：正常构图", [[sky_p, bird_p], [grass_p, water_p]])
    draw_patch_grid(712, 146, "重排图 I_B：上下颠倒", [[grass_p, water_p], [sky_p, bird_p]])

    # 汇流箭头进入中间池化盲区
    c.arrow((290, 472), (430, 560), fill=BLUE, width=3.6)
    c.arrow((910, 472), (770, 560), fill=AMBER, width=3.6)

    # 中间池化恒等反例框
    c.card((92, 566, 1108, 868), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((600, 610), "无位置编码特征提取 + 全局平均池化",
           font=get_font("bold", 28), fill=OCHRE_RED, anchor="mm")
    c.text((600, 660), "f(x_k) 仅依赖图块自身内容，加法交换律抹平空间顺序！",
           font=get_font("reg", 25), fill=INK, anchor="mm")
    c.line([(130, 696), (1070, 696)], fill=OCHRE_RED, width=1.6)
    c.text((600, 744), "z_avg(I_A) ≡ z_avg(I_B) = (f₁ + f₂ + f₃ + f₄) / 4 = [0.50, 0.50]",
           font=get_font("monobold", 25), fill=OCHRE_RED, anchor="mm")
    c.text((600, 808), "输出表征完全相等 → 模型无法分辨“蓝天在上”还是“蓝天在下”",
           font=get_font("bold", 25), fill=INK, anchor="mm")

    c.arrow((600, 870), (600, 944), fill=BLUE, width=3.6)

    # 底部修正定理结论框
    c.card((92, 950, 1108, 1264), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.pill((416, 1004), "✓ 破除置换对称：显式注入 2D 位置编码 p_(r,c)",
           font=get_font("bold", 26), fill=BLUE, text_fill=INK_ON_DARK, pad_x=20, pad_y=7)
    c.multiline(126, 1062,
                "输入改为 x'_(r,c) = x_(r,c) + p_(r,c)（或施加 2D-RoPE 旋转位置编码）。\n"
                "此时“第 1 行蓝天 f(x_天 + p_11)”与“第 2 行蓝天 f(x_天 + p_21)”映射为截然不同的特征向量，空间构图信息得以完整保留。",
                get_font("reg", 26), 948, fill=INK, line_gap=11)

    return c.save("v2_fig07a_vit_patch_pool.png")


# ============================================================================
# 14. v2_fig07b_dit_dual_stream.png (~1950x1200, wide)
# ============================================================================
def build_v2_fig07b():
    W, H = 1950, 1200
    c = HiResCanvas(W, H)

    c.text((64, 30), "扩散分布演化与音视频双流联合 DiT 架构",
           font=get_font("bold", 35), fill=INK)

    # 上半部：扩散分布演化曲线（无缝暖纸/极淡暖灰圆角容器内）
    c.card((64, 96, 1886, 488), radius=16, fill=BG_WARM, outline=BORDER, width=1.8)
    fig, ax = plt.subplots(figsize=(8.85, 1.82), dpi=200, facecolor=BG_WARM)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.14)
    ax.set_facecolor(BG_WARM)

    xv = np.linspace(-3.5, 3.5, 240)
    d0 = 0.58 * np.exp(-((xv + 1.25) / 0.42) ** 2) + 0.72 * np.exp(-((xv - 1.15) / 0.36) ** 2)
    dt_m = 0.46 * np.exp(-((xv + 0.65) / 0.85) ** 2) + 0.50 * np.exp(-((xv - 0.60) / 0.82) ** 2)
    dT = 0.68 * np.exp(-(xv / 1.15) ** 2)

    offsets = [(0.0, d0, BLUE, r"清晰流形 $x_0 \sim p_{\mathrm{data}}$"),
               (9.4, dt_m, AMBER, r"带噪潜态 $x_t$"),
               (18.8, dT, MUTED, r"高斯噪声 $x_T \sim \mathcal{N}(0, I)$")]

    for x_off, dens, col, title_s in offsets:
        ax.fill_between(xv + x_off, 0, dens, color=col, alpha=0.24)
        ax.plot(xv + x_off, dens, color=col, lw=2.6)
        ax.text(x_off, 0.90, title_s, ha="center", va="bottom",
                fontsize=13.5, fontweight="bold", color=col)

    ax.annotate("", xy=(5.7, 0.64), xytext=(3.5, 0.64),
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.8, ls="--"))
    ax.text(4.6, 0.73, "前向加噪 $q$", ha="center", fontsize=13.0, color=MUTED)
    ax.annotate("", xy=(3.5, 0.28), xytext=(5.7, 0.28),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.2))
    ax.text(4.6, 0.08, "DiT 去噪 $p_\\theta$", ha="center", fontsize=13.0, fontweight="bold", color=OCHRE_RED)

    ax.annotate("", xy=(15.1, 0.64), xytext=(12.9, 0.64),
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.8, ls="--"))
    ax.text(14.0, 0.73, "逐步注噪", ha="center", fontsize=13.0, color=MUTED)
    ax.annotate("", xy=(12.9, 0.28), xytext=(15.1, 0.28),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.2))
    ax.text(14.0, 0.08, "采样起点", ha="center", fontsize=13.0, fontweight="bold", color=OCHRE_RED)

    ax.set_xlim(-4.3, 24.0)
    ax.set_ylim(0, 1.22)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    c.paste_mpl(fig, pos=(90, 110), dpi=200)

    # 下半部：Joint MM-DiT Block
    c.card((64, 520, 1886, 1152), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.text((975, 566), "音视频双流联合扩散 Transformer（Joint MM-DiT Block）",
           font=get_font("bold", 30), fill=BLUE_DEEP, anchor="mm")

    # 左侧双模态流输入
    c.card((96, 626, 540, 824), radius=14, fill=BG_PAPER, outline=BLUE, width=2.0)
    c.text((318, 676), "视频图块流 Zₜ^(V)", font=get_font("bold", 27), fill=BLUE, anchor="mm")
    c.text((318, 728), "+ 3D 时空位置编码", font=get_font("reg", 25), fill=INK, anchor="mm")
    c.text((318, 776), "(帧号 t, 行 r, 列 c)", font=get_font("mono", 24), fill=MUTED, anchor="mm")

    c.card((96, 868, 540, 1066), radius=14, fill=BG_PAPER, outline=AMBER, width=2.0)
    c.text((318, 918), "音频频谱流 Zₜ^(A)", font=get_font("bold", 27), fill=AMBER, anchor="mm")
    c.text((318, 970), "+ 1D 时间同步编码", font=get_font("reg", 25), fill=INK, anchor="mm")
    c.text((318, 1018), "(共享统一时间戳 t)", font=get_font("mono", 24), fill=MUTED, anchor="mm")

    # 中间 2×2 联合注意力矩阵
    c.card((624, 614, 1420, 1116), radius=14, fill=BG_PAPER, outline=BLUE_DEEP, width=2.2)
    c.text((1022, 654), "全序列拼接联合注意力矩阵", font=get_font("bold", 27), fill=BLUE_DEEP, anchor="mm")

    quads = [
        (652, 694, 1006, 886, "V ↔ V", "画面时空连贯\n运动轨迹一致", BLUE_TINT, BLUE),
        (1038, 694, 1392, 886, "V ← A", "以音控画交叉\n鼓点驱动口型", OCHRE_RED_TINT, OCHRE_RED),
        (652, 906, 1006, 1098, "A ← V", "以画配音交叉\n碰撞决定音色", OCHRE_RED_TINT, OCHRE_RED),
        (1038, 906, 1392, 1098, "A ↔ A", "音频旋律语义\n韵律与底噪", AMBER_TINT, AMBER),
    ]
    for qx0, qy0, qx1, qy1, qt, qd, qbg, qcol in quads:
        c.card((qx0, qy0, qx1, qy1), radius=12, fill=qbg, outline=qcol, width=1.9)
        c.text(((qx0 + qx1) / 2, qy0 + 42), qt, font=get_font("monobold", 28), fill=qcol, anchor="mm")
        c.text(((qx0 + qx1) / 2, qy0 + 124), qd, font=get_font("reg", 25), fill=INK, anchor="mm")

    c.arrow((542, 725), (620, 774), fill=BLUE, width=3.6)
    c.arrow((542, 967), (620, 994), fill=AMBER, width=3.6)

    # 右侧同步去噪输出
    c.card((1496, 694, 1854, 1018), radius=14, fill=BG_PAPER, outline=BLUE, width=2.2)
    c.text((1675, 760), "联合预测噪声", font=get_font("bold", 28), fill=BLUE, anchor="mm")
    c.text((1675, 818), "ε_θ^(V), ε_θ^(A)", font=get_font("monobold", 26), fill=INK, anchor="mm")
    c.line([(1528, 862), (1822, 862)], fill=BLUE_MID, width=1.8)
    c.text((1675, 934), "原生帧级声画\n同源同步生成", font=get_font("bold", 26), fill=BLUE_DEEP, anchor="mm")
    c.arrow((1422, 856), (1492, 856), fill=BLUE, width=3.6)

    return c.save("v2_fig07b_dit_dual_stream.png")


# ============================================================================
# 15. v2_fig08a_min_priv_venn.png (~1200x1200, half)
# ============================================================================
def build_v2_fig08a():
    fig, ax1 = plt.subplots(figsize=(5.4545, 5.4545), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.04, right=0.96, top=0.89, bottom=0.06)

    ax1.set_facecolor(BG_PAPER)
    ax1.set_aspect("equal")
    ax1.set_title(r"最小权限交集 $E_i = P \cap R_i$", fontsize=15.5, fontweight="bold", pad=12, color=INK)

    c_left  = Circle((-0.62, 0.05), 1.12, facecolor=BLUE_TINT, edgecolor=BLUE, lw=2.4, alpha=0.88)
    c_right = Circle((0.62, 0.05),  1.12, facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=2.4, alpha=0.84)
    ax1.add_patch(c_left)
    ax1.add_patch(c_right)

    yy = np.linspace(-0.93, 0.93, 240)
    x_r_bound = -0.62 + np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    x_l_bound =  0.62 - np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    ax1.fill_betweenx(yy + 0.05, x_l_bound, x_r_bound, color=BLUE, alpha=0.94, zorder=4)

    ax1.text(-1.14, 0.16, "任务必需 $P$\n(仅读报表)", ha="center", va="center",
             fontsize=13.2, fontweight="bold", color=BLUE, zorder=5)
    ax1.text(1.14, 0.16, "静态权限集 $R_i$\n(含高危操作)", ha="center", va="center",
             fontsize=13.2, fontweight="bold", color=OCHRE_RED, zorder=5)
    ax1.text(0.0, 0.06, "生效令牌\n$E_i=P\\cap R_i$", ha="center", va="center",
             fontsize=13.0, fontweight="bold", color=INK_ON_DARK, zorder=6)

    ax1.text(0.0, -1.36, r"剥离高危暴露面 $R_i \setminus P$，从机制上杜绝越权",
             ha="center", va="center", fontsize=13.2, fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.32", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2))

    ax1.set_xlim(-1.90, 1.90)
    ax1.set_ylim(-1.66, 1.36)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_visible(False)

    return save_mpl_exact(fig, "v2_fig08a_min_priv_venn.png", 1200, 1200)


# ============================================================================
# 16. v2_fig08b_watermark_ztest.png (~1200x1260, half)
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
             title=r"绿名单统计水印检验（$p_0=0.5$，$n=200$）",
             xlabel=r"命中绿名单词元比例 $\hat{p} = G / n$",
             ylabel="零假设概率密度",
             grid_axis="x",
             title_size=14.6, label_size=13.5, tick_size=12.5)

    ax2.plot(p_grid, pdf_null, color=BLUE, lw=2.8, label=r"自然文本 $H_0:\mathcal{N}(0.5,\sigma^2)$")
    ax2.fill_between(p_grid[p_grid <= p_crit], 0, pdf_null[p_grid <= p_crit], color=BLUE_TINT, alpha=0.80)
    ax2.fill_between(p_grid[p_grid >= p_crit], 0, pdf_null[p_grid >= p_crit], color=OCHRE_RED, alpha=0.82,
                     label=r"拒绝域尾部 ($z > 3.0$)")

    ax2.axvline(p0, color=MUTED, linestyle=":", lw=1.6)
    ax2.axvline(p_crit, color=OCHRE_RED, linestyle="--", lw=2.0)
    ax2.text(p_crit + 0.012, 8.6, f"判定阈值\n${p_crit:.2f}$",
             fontsize=12.6, fontweight="bold", color=OCHRE_RED, ha="left")

    ax2.axvline(p_obs, color=AMBER, linestyle="-", lw=2.8)
    ax2.plot(p_obs, 0.5, "^", color=AMBER, markersize=9.5, zorder=6)
    ax2.annotate("实测 $\\hat{p}=0.72$\n($z=6.1$ 含水印!)",
                 xy=(p_obs, 3.0), xytext=(0.742, 6.2),
                 fontsize=12.4, fontweight="bold", color=AMBER_DEEP,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.5))

    ax2.set_xlim(0.34, 0.90)
    ax2.set_ylim(0, 14.2)
    ax2.legend(loc="upper left", fontsize=11.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v2_fig08b_watermark_ztest.png", 1200, 1260)


# ============================================================================
# 17. v2_fig08c_collab_feasible.png (~1200x1260, half)
# ============================================================================
def build_v2_fig08c():
    fig, ax3 = plt.subplots(figsize=(5.4545, 5.7272), dpi=220, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.89, bottom=0.14)

    modes = ["纯人工\n基准 $h$", "有效协作\n($g+v < h$)", "反生产力\n($g+v > h$)"]
    xm = np.arange(3)
    bw = 0.56

    style_ax(ax3,
             title=r"定理 8.3：人机协作净省时域 $g + v < h$",
             xlabel="协作模式对比",
             ylabel="任务总耗时拆解（分钟 min）",
             grid_axis="y",
             title_size=14.6, label_size=13.5, tick_size=12.5)

    ax3.bar(0, 60, width=bw, color=BLUE, edgecolor=INK, lw=1.1, label="纯人工 $h$")
    ax3.text(0, 30, "$h = 60$\nmin", ha="center", va="center",
             fontsize=13.0, fontweight="bold", color=INK_ON_DARK)

    ax3.bar(1, 12, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.1, label="生成耗时 $g$")
    ax3.bar(1, 18, bottom=12, width=bw, color=BLUE_MID, edgecolor=INK, lw=1.1, label="核验耗时 $v$")
    ax3.bar(1, 30, bottom=30, width=bw, facecolor="none", edgecolor=BLUE, lw=1.8, linestyle="--", zorder=3)
    ax3.text(1, 6, "$g=12$", ha="center", va="center", fontsize=12.2, fontweight="bold", color=INK_ON_DARK)
    ax3.text(1, 21, "$v=18$", ha="center", va="center", fontsize=12.2, fontweight="bold", color=INK_ON_DARK)
    ax3.text(1, 45, "净省\n30m", ha="center", va="center", fontsize=12.6, fontweight="bold", color=BLUE, zorder=6,
             bbox=dict(boxstyle="round,pad=0.18", facecolor=BG_PAPER, edgecolor="none", alpha=0.96))

    ax3.bar(2, 22, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.1)
    ax3.bar(2, 50, bottom=22, width=bw, color=OCHRE_RED, edgecolor=INK, lw=1.1, label="返工耗时 $v'$")
    ax3.text(2, 11, "$g=22$", ha="center", va="center", fontsize=12.2, fontweight="bold", color=INK_ON_DARK)
    ax3.text(2, 47, "返工\n50m", ha="center", va="center", fontsize=12.6, fontweight="bold", color=INK_ON_DARK)
    ax3.text(2, 74.5, "72m > h (倒贴)", ha="center", va="bottom",
             fontsize=12.6, fontweight="bold", color=OCHRE_RED)

    ax3.axhline(60, color=BLUE, linestyle="--", lw=1.8)
    ax3.set_xticks(xm)
    ax3.set_xticklabels(modes, fontsize=12.6, fontweight="bold")
    ax3.set_xlim(-0.56, 2.62)
    ax3.set_ylim(0, 98)
    ax3.legend(loc="upper left", fontsize=11.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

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
    print(f"开始在 {OUT_DIR} 生成全部 {len(ALL_SPLIT_BUILDERS)} 张 Vol 2 拆分高清图表...")
    for idx, fn in enumerate(ALL_SPLIT_BUILDERS, 1):
        p = fn()
        with Image.open(p) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (0, 0))
            kb = p.stat().st_size / 1024.0
        print(f"[{idx:02d}/{len(ALL_SPLIT_BUILDERS):02d}] {p.name:<34s} | {w:4d}x{h:<4d} px | DPI={dpi[0]:.0f} | {kb:6.1f} KB")


if __name__ == "__main__":
    main()
