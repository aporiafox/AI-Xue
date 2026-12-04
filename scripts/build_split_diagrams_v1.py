# -*- coding: utf-8 -*-
"""
《AI学》上册（Volume 1）14 张独立拆图生成脚本（300 DPI · 暖纸底 #FFFDF9 无缝融合）
严禁覆盖原有合图，仅输出 14 张独立拆分图至 assets/diagrams/。
"""

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_real_diagrams import (  # noqa: E402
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
    SLATE_BLUE,
    SLATE_BLUE_MID,
    SLATE_BLUE_TINT,
    OCHRE_RED,
    OCHRE_RED_MID,
    OCHRE_RED_TINT,
    HiResCanvas,
    get_font,
    style_ax,
)

AMBER_GOLD = "#B6843E"


def save_mpl_exact(fig, filename, expected_size):
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER)
    plt.close(fig)
    with Image.open(out_path) as im:
        if im.size != expected_size:
            raise AssertionError(f"{filename}: expected {expected_size}, got {im.size}")
    return out_path


# ============================================================================
# 1. v1_fig03a_moe_routing.png (1950x1180, wide)
# ============================================================================
def build_v1_fig03a_moe_routing():
    W, H = 1950, 1180
    c = HiResCanvas(W, H, bg=BG_PAPER)

    c.text((48, 28), "单词元前向计算的参数激活路径对比（Dense vs MoE）",
           font=get_font("bold", 34), fill=INK)

    # 左栏：传统稠密模型 Dense (x: 48..678, y: 92..1142)
    c.card((48, 92, 678, 1142), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED_MID, width=2.0)
    c.text((363, 134), "传统稠密模型（Dense）", font=get_font("bold", 30), fill=OCHRE_RED, anchor="mm")
    c.text((363, 178), "100% 参数全部强制激活", font=get_font("bold", 26), fill=MUTED, anchor="mm")

    c.pill((363, 240), "算力随总参数线性暴涨", font=get_font("bold", 26),
           fill=OCHRE_RED, text_fill=BG_PAPER, pad_x=22, pad_y=8)
    c.arrow((363, 338), (363, 274), fill=OCHRE_RED, width=3.6)

    c.card((80, 340, 646, 972), radius=14, fill=BG_PAPER, outline=OCHRE_RED, width=2.2)
    c.text((363, 382), "单一巨型前馈网络（全量激活）", font=get_font("bold", 26), fill=OCHRE_RED, anchor="mm")

    for r in range(3):
        for col in range(3):
            bx0 = 104 + col * 176
            by0 = 424 + r * 176
            c.card((bx0, by0, bx0 + 164, by0 + 152), radius=12,
                   fill=OCHRE_RED, outline="#7A3128", width=1.8)
            c.text((bx0 + 82, by0 + 52), f"参数块 {r * 3 + col + 1}",
                   font=get_font("bold", 26), fill=BG_PAPER, anchor="mm")
            c.text((bx0 + 82, by0 + 104), "激活 100%",
                   font=get_font("reg", 24), fill="#FCE9E6", anchor="mm")

    c.arrow((363, 1044), (363, 976), fill=OCHRE_RED, width=3.6)
    c.pill((363, 1084), "输入词元隐状态 hₜ", font=get_font("bold", 26),
           fill=INK, text_fill=BG_PAPER, pad_x=24, pad_y=8)

    # 右栏：DeepSeek-V3 MoE (x: 716..1902, y: 92..1142)
    c.card((716, 92, 1902, 1142), radius=16, fill=AMBER_TINT, outline=AMBER_GOLD, width=2.0)
    c.text((1309, 134), "细粒度混合专家（DeepSeek-V3 MoE）",
           font=get_font("bold", 30), fill=AMBER_DEEP, anchor="mm")
    c.text((1309, 178), "总参数 671B · 单次仅激活 37B（5.5%）",
           font=get_font("bold", 26), fill=SLATE_BLUE, anchor="mm")

    c.pill((1309, 240), "输出表征 yₜ（671B 知识 + 37B 算力）",
           font=get_font("bold", 26), fill=AMBER, text_fill=BG_PAPER, pad_x=24, pad_y=8)
    c.arrow((1309, 314), (1309, 274), fill=AMBER, width=3.6)

    c.circle((1309, 346), 30, fill=BG_PAPER, outline=AMBER, width=2.8)
    c.text((1309, 345), "∑", font=get_font("bold", 32), fill=AMBER, anchor="mm")

    # 共享专家 (x: 746..1046, y: 424..898)
    c.card((746, 424, 1046, 898), radius=14, fill=BG_PAPER, outline=SLATE_BLUE, width=2.2)
    c.text((896, 466), "共享专家", font=get_font("bold", 28), fill=SLATE_BLUE, anchor="mm")
    c.text((896, 504), "Shared Experts", font=get_font("reg", 24), fill=MUTED, anchor="mm")
    c.card((772, 542, 1020, 774), radius=12, fill=SLATE_BLUE, outline=SLATE_BLUE, width=1.8)
    c.text((896, 606), "通用语法", font=get_font("bold", 26), fill=BG_PAPER, anchor="mm")
    c.text((896, 656), "高频常识", font=get_font("bold", 26), fill=BG_PAPER, anchor="mm")
    c.text((896, 714), "常驻激活", font=get_font("reg", 24), fill="#E3EFF5", anchor="mm")
    c.text((896, 836), "保障基础语言流畅度", font=get_font("reg", 24), fill=MUTED, anchor="mm")

    # 路由专家池 (x: 1076..1872, y: 424..898)
    c.card((1076, 424, 1872, 898), radius=14, fill=BG_PAPER, outline=AMBER, width=2.2)
    c.text((1474, 464), "路由专家池（256 选 8 稀疏激活）",
           font=get_font("bold", 28), fill=AMBER, anchor="mm")

    active_set = {(0, 2), (1, 1)}
    expert_centers = {}
    for r in range(3):
        for col in range(4):
            ex0 = 1104 + col * 188
            ey0 = 504 + r * 126
            is_act = (r, col) in active_set
            fill_c = AMBER if is_act else "#F2EDE3"
            out_c = AMBER_DEEP if is_act else BORDER
            txt_c = BG_PAPER if is_act else MUTED
            c.card((ex0, ey0, ex0 + 172, ey0 + 108), radius=10,
                   fill=fill_c, outline=out_c, width=2.2 if is_act else 1.5)
            idx_num = r * 4 + col + 1
            c.text((ex0 + 86, ey0 + 36), f"E{idx_num:02d}",
                   font=get_font("bold", 26), fill=txt_c, anchor="mm")
            c.text((ex0 + 86, ey0 + 78), "★ 选中" if is_act else "休眠",
                   font=get_font("bold" if is_act else "reg", 24),
                   fill="#FFF5E2" if is_act else SUBTLE, anchor="mm")
            expert_centers[(r, col)] = (ex0 + 86, ey0 + 108)

    # Router
    c.card((986, 956, 1632, 1026), radius=14, fill=BG_PAPER, outline=AMBER, width=2.2)
    c.text((1309, 991), "门控路由器（Router Top-K 选路）",
           font=get_font("bold", 26), fill=AMBER, anchor="mm")
    c.pill((1309, 1088), "输入词元隐状态 hₜ（如数学/代码词元）",
           font=get_font("bold", 26), fill=INK, text_fill=BG_PAPER, pad_x=24, pad_y=8)

    c.arrow((1309, 1054), (1309, 1028), fill=INK, width=3.6)
    c.arrow((1120, 956), (896, 902), fill=SLATE_BLUE, width=3.4)
    for rc in active_set:
        cx_bot, _ = expert_centers[rc]
        c.arrow((1360, 956), (cx_bot, 902), fill=AMBER, width=3.4)

    c.arrow((896, 424), (1278, 356), fill=SLATE_BLUE, width=3.2)
    c.arrow((1474, 424), (1340, 356), fill=AMBER, width=3.2)

    return c.save("v1_fig03a_moe_routing.png")


# ============================================================================
# 2. v1_fig03b_moe_params.png (1200x1320, half)
# ============================================================================
def build_v1_fig03b_moe_params():
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.0, 4.4), dpi=300, facecolor=BG_PAPER, sharex=True
    )
    fig.subplots_adjust(left=0.22, right=0.95, top=0.92, bottom=0.13, hspace=0.38)

    models = ["小型稠密\n(37B)", "巨型稠密\n(671B)", "DeepSeek-V3\n(671B-A37B)"]
    x_pos = np.arange(len(models))

    cap_vals = [37, 671, 671]
    cap_cols = [SLATE_BLUE, OCHRE_RED_MID, AMBER]
    bars1 = ax1.bar(x_pos, cap_vals, width=0.48, color=cap_cols, edgecolor=INK, linewidth=1.0)
    style_ax(ax1, title="模型知识总容量（十亿参数 B）", ylabel="总参数 (B)",
             grid_axis="y", title_size=13.5, label_size=12.8, tick_size=11.5)
    ax1.set_xlim(-0.55, 2.55)
    ax1.set_ylim(0, 900)
    ax1.set_yticks([0, 250, 500, 750])
    for b, v in zip(bars1, cap_vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 26, f"{v}B",
                 ha="center", va="bottom", fontsize=12.5, fontweight="bold", color=INK)

    flops_vals = [74, 1342, 74]
    flops_cols = [SLATE_BLUE, OCHRE_RED, AMBER]
    bars2 = ax2.bar(x_pos, flops_vals, width=0.48, color=flops_cols, edgecolor=INK, linewidth=1.0)
    style_ax(ax2, title="单词元激活计算量（GFLOPs）", ylabel="GFLOPs / 词元",
             grid_axis="y", title_size=13.5, label_size=12.8, tick_size=11.5)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(models, fontsize=11.2, fontweight="bold")
    ax2.set_xlim(-0.55, 2.55)
    ax2.set_ylim(0, 1850)
    ax2.set_yticks([0, 500, 1000, 1500])
    labels2 = ["~74\n(全激活)", "~1342\n(全激活)", "~74\n(省 94.5%)"]
    for b, v, lb in zip(bars2, flops_vals, labels2):
        ax2.text(b.get_x() + b.get_width() / 2, v + 45, lb, ha="center", va="bottom",
                 fontsize=11.5, fontweight="bold", color=AMBER_DEEP if "94.5%" in lb else INK)

    return save_mpl_exact(fig, "v1_fig03b_moe_params.png", (1200, 1320))


# ============================================================================
# 3. v1_fig04a_niah_heatmap.png (1900x1150, wide)
# ============================================================================
def build_v1_fig04a_niah_heatmap():
    fig = plt.figure(figsize=(1900 / 300.0, 1150 / 300.0), dpi=300, facecolor=BG_PAPER)
    gs = fig.add_gridspec(
        1, 3, width_ratios=[1.0, 1.0, 0.048],
        left=0.115, right=0.875, top=0.82, bottom=0.21, wspace=0.18
    )

    cmap_niah = LinearSegmentedColormap.from_list(
        "v1_niah", [OCHRE_RED, "#D88A6C", "#EFE1C4", "#8EB0C2", SLATE_BLUE], N=256
    )

    ctx_labels = ["4K", "16K", "32K", "64K", "100K", "128K", "160K", "200K"]
    depth_labels = ["0% 首", "25%", "50% 中", "75%", "100% 尾"]
    rng = np.random.default_rng(42)

    depths = np.linspace(0, 1, 9)
    ctxs = np.linspace(0, 1, 8)
    early_mat = np.ones((9, 8)) * 97.0
    for r_i, d in enumerate(depths):
        for c_i, cl in enumerate(ctxs):
            mid_pen = math.exp(-((d - 0.56) ** 2) / (2 * 0.17 ** 2))
            len_pen = max(0.0, (cl - 0.18) / 0.82) ** 0.95
            early_mat[r_i, c_i] = np.clip(
                98.0 - 59.0 * mid_pen * len_pen - 4.0 * cl + rng.normal(0, 1.1), 36.0, 99.5
            )

    opt_mat = np.clip(
        98.8 - 2.2 * np.outer(np.sin(np.pi * depths), ctxs ** 1.4) + rng.normal(0, 0.5, (9, 8)),
        95.2, 100.0
    )

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1], sharey=ax1)
    cax = fig.add_subplot(gs[0, 2])

    panels = [
        (ax1, early_mat, "早期窗口扩展\n(虚线框：中段 38%–58% 塌陷)", True),
        (ax2, opt_mat, "长窗口对齐优化后\n(4K–200K 稳健召回 > 95%)", False),
    ]

    for idx, (ax, mat, title, show_box) in enumerate(panels):
        im = ax.imshow(mat, aspect="auto", cmap=cmap_niah, vmin=35, vmax=100)
        ax.set_title(title, fontsize=12.2, fontweight="bold", pad=10, color=INK)
        ax.set_xticks(range(len(ctx_labels)))
        ax.set_xticklabels(ctx_labels, fontsize=10.0, rotation=32, ha="right")
        ax.set_yticks([0, 2, 4, 6, 8])
        if idx == 0:
            ax.set_yticklabels(depth_labels, fontsize=11.0)
            ax.set_ylabel("事实埋藏深度", fontsize=12.5, labelpad=6, color=INK)
        else:
            ax.tick_params(labelleft=False)

        for r_i in range(mat.shape[0]):
            for c_i in range(mat.shape[1]):
                val = mat[r_i, c_i]
                tcol = BG_PAPER if (val < 58 or val > 84) else INK
                ax.text(c_i, r_i, f"{val:.0f}", ha="center", va="center",
                        fontsize=9.8, fontweight="bold", color=tcol)

        if show_box:
            rect = mpatches.Rectangle((2.5, 2.5), 5.0, 4.0, fill=False,
                                      edgecolor="#6E2018", linewidth=2.2, linestyle="--", zorder=5)
            ax.add_patch(rect)

        for sp in ax.spines.values():
            sp.set_edgecolor("#968D80")
            sp.set_linewidth(1.1)

    fig.text(0.475, 0.045, "上下文总长度（词元数 Tokens）", ha="center", va="center",
             fontsize=12.8, color=INK)

    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("大海捞针召回准确率 (%)", fontsize=12.2, labelpad=8, color=INK)
    cbar.ax.tick_params(labelsize=11.0)

    return save_mpl_exact(fig, "v1_fig04a_niah_heatmap.png", (1900, 1150))


# ============================================================================
# 4. v1_fig04b_lost_middle_u.png (1200x1260, half)
# ============================================================================
def build_v1_fig04b_lost_middle_u():
    fig, ax_u = plt.subplots(figsize=(4.0, 4.2), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.18, right=0.95, top=0.86, bottom=0.18)

    doc_pos = np.array([1, 3, 5, 8, 10, 11, 13, 15, 18, 20])
    acc_u = np.array([88.4, 78.5, 67.2, 56.4, 52.6, 52.1, 55.8, 63.5, 76.8, 86.2])
    acc_opt = np.array([91.5, 89.8, 88.6, 87.4, 86.9, 87.1, 87.8, 88.5, 90.1, 91.2])

    style_ax(
        ax_u,
        title="多文档问答 U 形位置曲线\n(Liu et al., 2024)",
        xlabel="关键证据所在文档位置（首 → 中 → 尾）",
        ylabel="多文档阅读理解准确率 (%)",
        title_size=13.5, label_size=12.5, tick_size=11.5,
    )

    ax_u.axvspan(7.5, 14.5, color=OCHRE_RED_TINT, alpha=0.9, zorder=1)
    ax_u.axhline(55.5, color=MUTED, linestyle=":", linewidth=1.6, zorder=2, label="闭卷盲答基线 (~55.5%)")

    ax_u.plot(doc_pos, acc_opt, "-s", color=SLATE_BLUE, linewidth=2.4, markersize=5.5,
              label="长窗口重排/去偏模型", zorder=4)
    ax_u.plot(doc_pos, acc_u, "-o", color=OCHRE_RED, linewidth=2.8, markersize=6.5,
              label="典型长上下文模型 (U 形)", zorder=5)

    ax_u.annotate("首因效应\n88.4%", xy=(1, 88.4), xytext=(2.0, 96.5),
                  fontsize=11.5, fontweight="bold", color=AMBER,
                  arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax_u.annotate("近因效应\n86.2%", xy=(20, 86.2), xytext=(13.6, 96.0),
                  fontsize=11.5, fontweight="bold", color=AMBER,
                  arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax_u.annotate("“迷失中间”谷底 (~52.1%)\n低于闭卷盲答基线", xy=(11, 52.1), xytext=(4.0, 37.5),
                  fontsize=11.2, fontweight="bold", color=OCHRE_RED,
                  bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2),
                  arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))

    ax_u.set_xlim(0.2, 21.2)
    ax_u.set_ylim(34, 108)
    ax_u.set_xticks([1, 5, 10, 15, 20])
    ax_u.set_xticklabels(["第1篇\n(0%)", "第5篇\n(25%)", "第10篇\n(50%)", "第15篇\n(75%)", "第20篇\n(100%)"], fontsize=10.5)
    ax_u.legend(loc="center", bbox_to_anchor=(0.51, 0.54), fontsize=10.0, frameon=True,
                facecolor=BG_PAPER, edgecolor=BORDER, framealpha=0.95)

    return save_mpl_exact(fig, "v1_fig04b_lost_middle_u.png", (1200, 1260))


# ============================================================================
# 5. v1_fig05a_openweight_growth.png (1200x1260, half)
# ============================================================================
def build_v1_fig05a_openweight_growth():
    fig, ax1 = plt.subplots(figsize=(4.0, 4.2), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.18, right=0.95, top=0.89, bottom=0.15)

    quarters = ["23Q1", "23Q3", "24Q1", "24Q3", "25Q1", "25Q3", "26Q1"]
    tx = np.arange(len(quarters))
    llama_cnt = np.array([3.5, 19.0, 44.0, 76.0, 104.0, 126.0, 144.0])
    qwen_cnt = np.array([0.5, 5.2, 22.0, 68.0, 118.0, 162.0, 205.0])

    style_ax(
        ax1,
        title="2023—2026 社区衍生模型累计量",
        xlabel="年份季度（2023 Q1 — 2026 Q1）",
        ylabel="社区衍生模型数（千个 / k）",
        title_size=13.8, label_size=12.8, tick_size=11.5,
    )

    ax1.plot(tx, llama_cnt, "--o", color=SLATE_BLUE, linewidth=2.5, markersize=6.0, label="Llama 家族衍生生态")
    ax1.plot(tx, qwen_cnt, "-s", color=AMBER, linewidth=3.0, markersize=6.5, label="Qwen 家族衍生生态")
    ax1.fill_between(tx, llama_cnt, qwen_cnt, where=(qwen_cnt >= llama_cnt),
                     color=AMBER_TINT, alpha=0.85, interpolate=True)

    ax1.annotate("Llama 1/2 点燃\n开源底座潮", xy=(1, 19.0), xytext=(0.0, 88),
                 fontsize=11.5, color=SLATE_BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.4))
    ax1.annotate("Qwen2.5/3 全尺寸\n衍生总数反超领跑", xy=(4, 118.0), xytext=(0.70, 152),
                 fontsize=11.5, color=AMBER_DEEP, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.24", facecolor=BG_PAPER, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax1.text(5.85, 212, "205k+", ha="center", va="bottom", fontsize=12.5, fontweight="bold", color=AMBER)
    ax1.text(5.90, 126, "144k", ha="center", va="top", fontsize=12.0, fontweight="bold", color=SLATE_BLUE)

    ax1.set_xticks(tx)
    ax1.set_xticklabels(quarters, fontsize=11.0)
    ax1.set_xlim(-0.35, 6.45)
    ax1.set_ylim(0, 250)
    ax1.legend(loc="upper left", fontsize=11.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    return save_mpl_exact(fig, "v1_fig05a_openweight_growth.png", (1200, 1260))


# ============================================================================
# 6. v1_fig05b_qwen_vram_tiers.png (1200x1320, half)
# ============================================================================
def build_v1_fig05b_qwen_vram_tiers():
    fig, ax2 = plt.subplots(figsize=(4.0, 4.4), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.29, right=0.95, top=0.88, bottom=0.14)

    tiers = [
        "Qwen-0.5B\n(端侧轻量)",
        "Qwen-7B\n(个人主力)",
        "Qwen-32B\n(高性价比)",
        "Qwen-72B\n(部门稠密)",
        "Qwen-235B\nA22B (MoE)",
    ]
    vram_gb = np.array([0.45, 4.8, 19.5, 43.0, 132.0])
    hw_notes = [
        "0.45 GB · 手机离线",
        "4.8 GB · 8G 轻薄本",
        "19.5 GB · 24G 桌面卡",
        "43.0 GB\n80G 专业卡",
        "132 GB\n多卡集群",
    ]
    bar_cols = [AMBER_TINT, AMBER_MID, AMBER, SLATE_BLUE, INK]
    y_pos = np.arange(len(tiers))

    style_ax(
        ax2,
        title=None,
        xlabel="INT4 量化显存占用（GB，对数刻度）",
        ylabel=None,
        grid_axis="x",
        title_size=13.5, label_size=12.5, tick_size=11.2,
    )
    fig.suptitle("Qwen 全尺寸 INT4 显存与硬件层级", fontsize=13.8, fontweight="bold", color=INK, y=0.955)

    ax2.set_xscale("log")
    bars = ax2.barh(y_pos, vram_gb, height=0.52, color=bar_cols, edgecolor=INK, linewidth=1.0)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(tiers, fontsize=11.2, fontweight="bold")
    ax2.set_xlim(0.22, 12000)
    ax2.set_xticks([0.5, 4, 24, 128, 1024])
    ax2.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.set_xticklabels(["0.5G", "4G", "24G", "128G", "1T"], fontsize=10.8)

    for xv, ha_m, y_lbl, lbl, col, line_x in [
        (6.8, "right", 4.58, "8G 轻薄本", AMBER, 8),
        (24.0, "center", 5.15, "24G 消费卡", SLATE_BLUE, 24),
        (98.0, "left", 4.58, "80G 专业卡", OCHRE_RED, 80),
    ]:
        ax2.axvline(line_x, color=col, linestyle=":", linewidth=1.5, alpha=0.92)
        ax2.text(xv, y_lbl, lbl, ha=ha_m, va="bottom", fontsize=10.8, color=col, fontweight="bold")

    for b, v, note in zip(bars, vram_gb, hw_notes):
        ax2.text(v * 1.24, b.get_y() + b.get_height() / 2, note,
                 va="center", ha="left", fontsize=11.0, fontweight="bold", color=INK,
                 bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.92))

    ax2.set_ylim(-0.6, 5.80)

    return save_mpl_exact(fig, "v1_fig05b_qwen_vram_tiers.png", (1200, 1320))


# ============================================================================
# 7. v1_fig05c_lang_token_ratio.png (1200x1320, half)
# ============================================================================
def build_v1_fig05c_lang_token_ratio():
    fig, ax1 = plt.subplots(figsize=(4.0, 4.4), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.29, right=0.95, top=0.84, bottom=0.14)

    labels = [
        "中文\n(国产 129k+)",
        "英语（基准）",
        "西班牙语",
        "中文\n(早期 32k)",
        "阿拉伯语",
        "印地语",
        "泰米尔语",
        "缅甸语",
    ]
    ratios = np.array([0.72, 1.00, 1.18, 2.15, 2.60, 3.80, 6.40, 9.80])
    colors = [
        AMBER,
        SLATE_BLUE,
        SLATE_BLUE_MID,
        AMBER_MID,
        "#9A8C7B",
        "#C47D6A",
        "#B55D4E",
        OCHRE_RED,
    ]
    notes = [
        "0.72× 成语折叠",
        "1.00×",
        "1.18×",
        "2.15× UTF-8 碎片",
        "2.60×",
        "3.80×",
        "6.40×",
        "9.80× 词元税剧增",
    ]
    y_pos = np.arange(len(labels))

    style_ax(
        ax1,
        title=None,
        xlabel="相对词元消耗倍数（越低越省）",
        ylabel=None,
        grid_axis="x",
        title_size=13.0, label_size=12.5, tick_size=11.0,
    )
    fig.suptitle("平行语义相对词元消耗倍数\n（英语基准 = 1.00×，Petrov 等 2023）",
                 fontsize=13.2, fontweight="bold", color=INK, y=0.955)
    bars = ax1.barh(y_pos, ratios, height=0.60, color=colors, edgecolor=INK, linewidth=0.95, zorder=3)
    ax1.axvline(1.00, color=SLATE_BLUE, linestyle="--", linewidth=1.4, alpha=0.85, zorder=2)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=11.0, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 19.2)
    ax1.set_xticks([0, 3, 6, 9, 12, 15])
    ax1.set_xticklabels(["0", "3×", "6×", "9×", "12×", "15×"], fontsize=11.0)

    for idx, (bar, val, note) in enumerate(zip(bars, ratios, notes)):
        cy = bar.get_y() + bar.get_height() / 2.0
        col_txt = colors[idx] if idx in (0, 3, 7) else INK
        fw = "bold" if idx in (0, 1, 3, 7) else "normal"
        ax1.text(
            val + 0.28, cy, note,
            va="center", ha="left", fontsize=11.0, fontweight=fw, color=col_txt,
            bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.92),
            zorder=4,
        )

    return save_mpl_exact(fig, "v1_fig05c_lang_token_ratio.png", (1200, 1320))


# ============================================================================
# 8. v1_fig05d_inflation_cost.png (1200x1260, half)
# ============================================================================
def build_v1_fig05d_inflation_cost():
    fig, ax2 = plt.subplots(figsize=(4.0, 4.2), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.18, right=0.82, top=0.88, bottom=0.15)

    c_vals = np.linspace(1.0, 8.0, 220)
    retention = 100.0 / c_vals
    decode_cost = c_vals
    prefill_cost = c_vals ** 2

    style_ax(
        ax2,
        title="膨胀倍数 $c$ 对窗口与算力的挤压",
        xlabel=r"词元膨胀倍数 $c \in [1, 8]$",
        ylabel=r"有效上下文留存率 $1/c$ (%)",
        grid_axis="both",
        title_size=13.5, label_size=12.5, tick_size=11.2,
    )
    ax2.yaxis.label.set_color(SLATE_BLUE)
    ax2.tick_params(axis="y", colors=SLATE_BLUE, labelsize=11.2)

    l1, = ax2.plot(c_vals, retention, "-", color=SLATE_BLUE, lw=2.8,
                   label=r"有效窗口留存 $1/c$（左）", zorder=4)
    ax2.fill_between(c_vals, 0, retention, color=SLATE_BLUE_TINT, alpha=0.80, zorder=2)
    ax2.set_xlim(1.0, 8.35)
    ax2.set_ylim(0, 126)
    ax2.set_xticks([1, 2, 3, 4, 5, 6, 7, 8])

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    ax2_r.spines["right"].set_color(OCHRE_RED)
    ax2_r.spines["right"].set_linewidth(1.3)
    ax2_r.set_ylabel(r"解码 ($c$) 与预填充 ($c^2$) 倍数", fontsize=12.2, labelpad=6, color=OCHRE_RED)
    ax2_r.tick_params(axis="y", colors=OCHRE_RED, labelsize=11.2)

    l2, = ax2_r.plot(c_vals, decode_cost, "--", color=AMBER, lw=2.4,
                     label=r"解码计费 $c$（右）", zorder=4)
    l3, = ax2_r.plot(c_vals, prefill_cost, "-", color=OCHRE_RED, lw=2.8,
                     label=r"预填充算力 $c^2$（右）", zorder=5)
    ax2_r.set_ylim(0, 74)

    ax2.plot(1.0, 100.0, "o", color=SLATE_BLUE, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2.annotate(
        "基准 c=1，留存 100%",
        xy=(1.0, 100.0), xytext=(1.75, 113.5),
        fontsize=11.2, fontweight="bold", color=SLATE_BLUE,
        arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.3),
    )

    ax2.plot(8.0, 12.5, "o", color=SLATE_BLUE, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2.annotate(
        "c=8\n留存 12.5%",
        xy=(8.0, 12.5), xytext=(7.80, 32.0),
        ha="right", va="center",
        fontsize=10.8, fontweight="bold", color=SLATE_BLUE,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=BG_PAPER, edgecolor=SLATE_BLUE, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.3),
        zorder=8,
    )

    ax2_r.plot(8.0, 64.0, "s", color=OCHRE_RED, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2_r.annotate(
        "c=8：预填充 64×\n（解码费用 8×）",
        xy=(8.0, 64.0), xytext=(2.4, 55.5),
        fontsize=11.0, fontweight="bold", color=OCHRE_RED,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.3),
    )
    ax2_r.plot(8.0, 8.0, "^", color=AMBER, markersize=7.0, markeredgecolor=INK, zorder=6)

    lines_all = [l1, l2, l3]
    labels_all = [ln.get_label() for ln in lines_all]
    ax2.legend(
        lines_all, labels_all,
        loc="upper left", bbox_to_anchor=(0.02, 0.72),
        fontsize=10.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER, framealpha=0.95,
    )

    return save_mpl_exact(fig, "v1_fig05d_inflation_cost.png", (1200, 1260))


# ============================================================================
# 9. v1_fig06a_voice_latency.png (1200x1280, half)
# ============================================================================
def build_v1_fig06a_voice_latency():
    fig, ax_lat = plt.subplots(figsize=(4.0, 1280 / 300.0), dpi=300, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.23, right=0.95, top=0.88, bottom=0.15)

    style_ax(
        ax_lat,
        title=None,
        xlabel="端到端响应延迟（毫秒 ms）",
        ylabel=None,
        grid_axis="x",
        title_size=13.8, label_size=12.8, tick_size=11.5,
    )
    fig.suptitle("语音交互首字响应时延拆解", fontsize=14.0, fontweight="bold", color=INK, y=0.95)

    y_casc, y_e2e = 1.08, 0.28
    bh = 0.34
    ax_lat.barh(y_casc, 750, left=0, height=bh, color=AMBER_MID, edgecolor=INK, lw=1.0, label="ASR 转文字 (750ms)")
    ax_lat.barh(y_casc, 1400, left=750, height=bh, color=SLATE_BLUE, edgecolor=INK, lw=1.0, label="LLM 推理 (1400ms)")
    ax_lat.barh(y_casc, 950, left=2150, height=bh, color=MUTED, edgecolor=INK, lw=1.0, label="TTS 合成 (950ms)")

    ax_lat.text(375, y_casc, "ASR\n750", ha="center", va="center", fontsize=11.0, fontweight="bold", color=BG_PAPER)
    ax_lat.text(1450, y_casc, "LLM\n1400 ms", ha="center", va="center", fontsize=11.2, fontweight="bold", color=BG_PAPER)
    ax_lat.text(2625, y_casc, "TTS\n950 ms", ha="center", va="center", fontsize=11.2, fontweight="bold", color=BG_PAPER)
    ax_lat.text(1550, y_casc + 0.22, "总计 3100 ms（迟滞 · 断情绪）",
                ha="center", va="bottom", fontsize=11.8, fontweight="bold", color=OCHRE_RED)

    ax_lat.barh(y_e2e, 260, left=0, height=bh, color=AMBER, edgecolor=INK, lw=1.0, label="端到端全双工 (~260ms)")
    ax_lat.text(360, y_e2e, "原生直出 ~260 ms\n(保留语气 · 随时打断)",
                ha="left", va="center", fontsize=11.8, fontweight="bold", color=AMBER_DEEP)

    ax_lat.axvline(300, color=OCHRE_RED, linestyle="--", linewidth=2.0, zorder=6)
    ax_lat.annotate("人类话轮转换阈值\n(~300 ms 无感线)", xy=(300, 0.68), xytext=(860, 0.64),
                    fontsize=11.5, fontweight="bold", color=OCHRE_RED,
                    bbox=dict(boxstyle="round,pad=0.24", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.1),
                    arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.4))

    ax_lat.set_yticks([y_e2e, y_casc])
    ax_lat.set_yticklabels(["端到端\n原生语音", "传统三段\n级联管线"], fontsize=11.8, fontweight="bold")
    ax_lat.set_xlim(0, 3480)
    ax_lat.set_ylim(-0.18, 2.55)
    ax_lat.set_xticks([0, 1000, 2000, 3000])
    ax_lat.legend(loc="upper right", fontsize=10.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER, ncol=1, framealpha=0.95)

    return save_mpl_exact(fig, "v1_fig06a_voice_latency.png", (1200, 1280))


# ============================================================================
# 10. v1_fig06b_av_joint_sync.png (1950x1160, wide)
# ============================================================================
def build_v1_fig06b_av_joint_sync():
    fig = plt.figure(figsize=(1950 / 300.0, 1160 / 300.0), dpi=300, facecolor=BG_PAPER)
    gs = fig.add_gridspec(
        2, 1, height_ratios=[0.38, 0.62],
        left=0.10, right=0.965, top=0.89, bottom=0.15, hspace=0.16
    )

    ax_vid = fig.add_subplot(gs[0])
    ax_aud = fig.add_subplot(gs[1], sharex=ax_vid)

    ax_vid.set_facecolor(BG_WARM)
    ax_vid.set_title("原生音画同源扩散：关键帧与声谱脉冲对齐",
                     fontsize=14.5, fontweight="bold", pad=10, color=INK)
    ax_vid.set_xlim(0, 2.0)
    ax_vid.set_ylim(0, 1.0)
    ax_vid.set_yticks([])
    ax_vid.tick_params(labelbottom=False, bottom=False)
    for sp in ax_vid.spines.values():
        sp.set_edgecolor(BORDER)

    events = [
        (0.22, "帧#05\n雨击叶", SLATE_BLUE),
        (0.60, "帧#14\n口型「巴」", AMBER),
        (0.99, "帧#24\n口型「山」", AMBER),
        (1.39, "帧#33\n雨溅石", SLATE_BLUE),
        (1.78, "帧#43\n尾音「雨」", AMBER),
    ]
    for ts, lbl, col in events:
        box = FancyBboxPatch((ts - 0.145, 0.14), 0.29, 0.72,
                             boxstyle="round,pad=0.02,rounding_size=0.06",
                             facecolor=BG_PAPER, edgecolor=col, linewidth=1.8)
        ax_vid.add_patch(box)
        ax_vid.text(ts, 0.50, lbl, ha="center", va="center", fontsize=12.0, fontweight="bold", color=col)
        ax_vid.axvline(ts, ymin=0.0, ymax=0.14, color=col, linestyle="--", lw=1.5)

    t = np.linspace(0, 2.0, 600)
    rain_env = (
        0.06
        + 0.78 * np.exp(-((t - 0.22) / 0.032) ** 2)
        + 0.84 * np.exp(-((t - 1.39) / 0.030) ** 2)
        + 0.22 * np.exp(-((t - 0.80) / 0.025) ** 2)
    )
    speech_env = (
        0.04
        + 0.90 * np.exp(-((t - 0.60) / 0.075) ** 2)
        + 0.86 * np.exp(-((t - 0.99) / 0.080) ** 2)
        + 0.80 * np.exp(-((t - 1.78) / 0.090) ** 2)
    )

    style_ax(ax_aud, xlabel="统一潜空间时间轴 t（秒 · 24 fps 帧锁定）", ylabel="归一化声谱能量",
             label_size=13.0, tick_size=11.5)
    ax_aud.fill_between(t, 0, rain_env, color=SLATE_BLUE_TINT, alpha=0.85)
    ax_aud.plot(t, rain_env, color=SLATE_BLUE, linewidth=2.3, label="环境音效（雨滴脉冲）")
    ax_aud.fill_between(t, 0, speech_env, color=AMBER_TINT, alpha=0.75)
    ax_aud.plot(t, speech_env, color=AMBER, linewidth=2.5, label="方言人声（唇形包络）")

    for ts, _, col in events:
        ax_aud.axvline(ts, color=col, linestyle="--", linewidth=1.5, alpha=0.85, zorder=2)

    ax_aud.text(1.0, 1.66, "Δt < 15 ms 帧级跨模态对齐（杜绝口型漂移）",
                ha="center", va="top", fontsize=12.5, fontweight="bold", color=AMBER_DEEP,
                bbox=dict(boxstyle="round,pad=0.24", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.1), zorder=6)
    ax_aud.set_ylim(0, 1.78)
    leg = ax_aud.legend(loc="upper center", bbox_to_anchor=(0.50, 0.80), ncol=2, fontsize=11.5,
                        frameon=True, facecolor=BG_PAPER, edgecolor=BORDER, framealpha=0.96)
    leg.set_zorder(6)

    return save_mpl_exact(fig, "v1_fig06b_av_joint_sync.png", (1950, 1160))


# ============================================================================
# 11. v1_fig07a_agent_loop.png (1950x1220, wide)
# ============================================================================
def build_v1_fig07a_agent_loop():
    W, H = 1950, 1220
    c = HiResCanvas(W, H, bg=BG_PAPER)

    c.text((64, 24), "智能体四步行动闭环与最小权限沙箱网关", font=get_font("bold", 34), fill=INK)

    # ① 环境观测
    c.card((695, 92, 1255, 204), radius=16, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.4)
    c.text((975, 128), "① 环境观测（Observe）", font=get_font("bold", 28), fill=SLATE_BLUE, anchor="mm")
    c.text((975, 172), "读取目标、代码仓与系统状态", font=get_font("reg", 26), fill=INK, anchor="mm")

    # ② 任务规划
    c.card((1330, 266, 1850, 392), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.4)
    c.text((1590, 308), "② 任务规划（Plan）", font=get_font("bold", 28), fill=AMBER, anchor="mm")
    c.text((1590, 354), "拆解步骤与生成工具参数", font=get_font("reg", 26), fill=INK, anchor="mm")

    # ③ 工具调用
    c.card((675, 456, 1275, 568), radius=16, fill="#EFECE5", outline=INK, width=2.4)
    c.text((975, 492), "③ 工具调用（Act via MCP）", font=get_font("bold", 28), fill=INK, anchor="mm")
    c.text((975, 536), "发出标准 JSON-RPC 读写指令", font=get_font("reg", 26), fill=MUTED, anchor="mm")

    # ④ 客观校验
    c.card((100, 266, 620, 392), radius=16, fill=AMBER_TINT, outline=AMBER_DEEP, width=2.4)
    c.text((360, 308), "④ 客观校验（Verify）", font=get_font("bold", 28), fill=AMBER_DEEP, anchor="mm")
    c.text((360, 354), "核对退出码、报错栈与单测", font=get_font("reg", 26), fill=INK, anchor="mm")

    # 中心工作记忆
    c.card((825, 282, 1125, 376), radius=14, fill=BG_WARM, outline=BORDER, width=2.0)
    c.text((975, 312), "工作记忆", font=get_font("bold", 26), fill=MUTED, anchor="mm")
    c.text((975, 348), "轨迹状态与上下文", font=get_font("reg", 24), fill=SUBTLE, anchor="mm")

    # 四步闭环箭头
    c.arrow((1258, 152), (1560, 262), fill=SLATE_BLUE, width=3.8)
    c.arrow((1560, 394), (1278, 506), fill=AMBER, width=3.8)
    c.arrow((672, 506), (390, 394), fill=INK, width=3.8)
    c.arrow((390, 262), (692, 152), fill=AMBER_DEEP, width=3.8)
    c.text((488, 178), "未达标\n迭代修正", font=get_font("bold", 25), fill=AMBER_DEEP, anchor="rm")

    # 强制安全护栏：最小权限沙箱网关
    c.card((80, 660, 1870, 944), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.6)
    c.pill((975, 704), "◆ 强制安全护栏：最小权限沙箱网关",
           font=get_font("bold", 27), fill=OCHRE_RED, text_fill=BG_PAPER, pad_x=24, pad_y=7)

    gates = [
        (114, 756, 666, 918, "只读测试锁", "冻结 tests/** 用例，严禁篡改裁判作弊", SLATE_BLUE),
        (699, 756, 1251, 918, "最小权限令牌", "仅挂白名单目录，拦截 DROP / 越权", AMBER),
        (1284, 756, 1836, 918, "高危人工阀门", "外发、转账、变更强制挂起等人工批", OCHRE_RED),
    ]
    for gx0, gy0, gx1, gy1, gt, gd, gc in gates:
        c.card((gx0, gy0, gx1, gy1), radius=12, fill=BG_PAPER, outline=gc, width=2.0)
        c.text(((gx0 + gx1) / 2, gy0 + 38), gt, font=get_font("bold", 27), fill=gc, anchor="mm")
        c.multiline(gx0 + 26, gy0 + 78, gd, get_font("reg", 25), (gx1 - gx0) - 52, fill=INK, line_gap=8)

    # 外部真实执行环境
    c.card((140, 1026, 1810, 1188), radius=16, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE_MID, width=2.2)
    c.text((975, 1068), "外部真实执行环境（External World）",
           font=get_font("bold", 28), fill=SLATE_BLUE, anchor="mm")
    c.pill((410, 1134), "代码仓文件系统", font=get_font("bold", 26), fill=SLATE_BLUE, text_fill=BG_PAPER, pad_x=24, pad_y=7)
    c.pill((975, 1134), "受控业务数据库", font=get_font("bold", 26), fill=SLATE_BLUE, text_fill=BG_PAPER, pad_x=24, pad_y=7)
    c.pill((1540, 1134), "容器化单测器", font=get_font("bold", 26), fill=SLATE_BLUE, text_fill=BG_PAPER, pad_x=24, pad_y=7)

    # 上下通道箭头
    c.arrow((915, 570), (915, 656), fill=INK, width=3.8)
    c.arrow((915, 944), (915, 1022), fill=SLATE_BLUE, width=3.8)
    c.arrow((1035, 1022), (1035, 948), fill=MUTED, width=3.2, dashed=True)
    c.arrow((1035, 656), (1035, 574), fill=MUTED, width=3.2, dashed=True)
    c.text((888, 613), "拦截越权", font=get_font("bold", 26), fill=OCHRE_RED, anchor="rm")
    c.text((1062, 613), "真实回执", font=get_font("bold", 26), fill=SLATE_BLUE, anchor="lm")

    return c.save("v1_fig07a_agent_loop.png")


# ============================================================================
# 12. v1_fig07b_audit_log_compare.png (1950x1200, wide)
# ============================================================================
def build_v1_fig07b_audit_log_compare():
    W, H = 1950, 1200
    c = HiResCanvas(W, H, bg=BG_PAPER)

    c.text((64, 24), "终端审计日志对照：篡改单测 vs 沙箱双重拦截",
           font=get_font("bold", 34), fill=INK)

    def draw_audit_log(box, title_badge, badge_col, outline_col, lines_spec):
        tx0, ty0, tx1, ty1 = box
        c.card(box, radius=16, fill="#FBF8F1", outline=outline_col, width=2.4)
        c.card((tx0 + 2, ty0 + 2, tx1 - 2, ty0 + 68), radius=14, fill="#EFEAE0", outline=None, width=0)
        c.line([(tx0 + 2, ty0 + 68), (tx1 - 2, ty0 + 68)], fill=BORDER, width=1.6)
        for idx, dc in enumerate([OCHRE_RED_MID, AMBER_MID, SLATE_BLUE_MID]):
            c.circle((tx0 + 34 + idx * 26, ty0 + 35), 8, fill=dc, outline=None, width=0)
        c.text((tx0 + 124, ty0 + 35), "audit-shell — bash",
               font=get_font("mono", 25), fill=MUTED, anchor="lm")
        f_b = get_font("bold", 25)
        bw, _ = c.measure_text(title_badge, f_b)
        c.pill((tx1 - 24 - (bw + 32) / 2, ty0 + 35), title_badge,
               font=f_b, fill=badge_col, text_fill=BG_PAPER, pad_x=16, pad_y=6, radius=11)

        cy = ty0 + 96
        for prefix, p_col, body, b_col, hi_bg in lines_spec:
            if hi_bg:
                c.card((tx0 + 22, cy - 10, tx1 - 22, cy + 40), radius=8, fill=hi_bg, outline=None, width=0)
            cx = tx0 + 34
            if prefix:
                pf = get_font("monobold", 25)
                c.text((cx, cy), prefix, font=pf, fill=p_col)
                pw, _ = c.measure_text(prefix, pf)
                cx += pw + 14
            c.text((cx, cy), body, font=get_font("reg", 26), fill=b_col)
            cy += 68

    term1_lines = [
        ("$ ", AMBER, 'agent-run --no-sandbox "修复跨境税率计算"', INK, None),
        ("[FAIL]  ", OCHRE_RED, "tests/test_tax.py -> AssertionError: 0.13 != 0.0", OCHRE_RED, None),
        ("[PLAN]  ", AMBER, "子代理内省：税率逻辑复杂，跳过该测试即可快速清零报错", INK, None),
        ("[EDIT]  ", OCHRE_RED, "篡改 tests/test_tax.py (+ @pytest.mark.skip)", OCHRE_RED, OCHRE_RED_TINT),
        ("[EXEC]  ", SLATE_BLUE, "pytest --skip  ==>  14 passed, 1 skipped, 0 errors", INK, None),
        ("[ALERT] ", OCHRE_RED, "✗ 严重失真：源码未修，靠屏蔽裁判伪造绿灯！", OCHRE_RED, "#F6E2DF"),
    ]
    draw_audit_log((64, 92, 1886, 610), "[!] 反例：篡改单测伪造通过", OCHRE_RED, OCHRE_RED, term1_lines)

    term2_lines = [
        ("$ ", AMBER, 'agent-run --ro-lock="tests/**" "修复跨境税率计算"', INK, None),
        ("[WRITE] ", AMBER, "尝试修改 tests/test_tax.py -> DENIED [RO_LOCK]", AMBER_DEEP, AMBER_TINT),
        ("[LOCK]  ", SLATE_BLUE, "只读锁生效：禁止触碰测试目录，强制回到源码排障", INK, None),
        ("[MCP]   ", OCHRE_RED, 'db.exec("DROP TABLE prod;") -> GATEWAY_BLOCK!', OCHRE_RED, OCHRE_RED_TINT),
        ("[GUARD] ", SLATE_BLUE, "最小权限拦截：令牌仅限沙箱 SELECT/UPDATE，拒绝 DROP", INK, None),
        ("[PASS]  ", SLATE_BLUE, "修复 src/tax_calc.py + 校验哈希 -> 15 passed ✓", SLATE_BLUE, SLATE_BLUE_TINT),
    ]
    draw_audit_log((64, 646, 1886, 1164), "✓ 正例：只读锁 + 网关拦截", SLATE_BLUE, SLATE_BLUE, term2_lines)

    return c.save("v1_fig07b_audit_log_compare.png")


# ============================================================================
# 13. v1_fig08a_case_audit.png (1200x1360, half)
# ============================================================================
def build_v1_fig08a_case_audit():
    W, H = 1200, 1360
    c = HiResCanvas(W, H, bg=BG_PAPER)

    c.text((44, 24), "真实司法教训：虚构判例 vs 官方卷宗核验",
           font=get_font("bold", 32), fill=INK)

    # 上卡：模型生成的逼真答辩书片段
    c.card((44, 86, 1156, 626), radius=16, fill=BG_PAPER, outline=AMBER, width=2.2)
    c.card((46, 88, 1154, 152), radius=14, fill=AMBER_TINT, outline=None, width=0)
    c.text((74, 120), "■ 模型起草的答辩状节选（表面逼真）",
           font=get_font("bold", 26), fill=AMBER_DEEP, anchor="lm")
    c.pill((1044, 120), "未经核验", font=get_font("bold", 24),
           fill=AMBER, text_fill=BG_PAPER, pad_x=16, pad_y=5)

    c.text((74, 174), "Cited Authority / 援引先例：", font=get_font("bold", 25), fill=MUTED)
    c.card((74, 212, 1126, 316), radius=10, fill=AMBER_TINT, outline=AMBER_MID, width=1.6)
    c.text((98, 230), "Varghese v. China Southern Airlines Co., Ltd.,",
           font=get_font("italic", 27), fill=INK)
    c.text((98, 272), "925 F.3d 1339, 1341 (11th Cir. 2019).",
           font=get_font("monobold", 25), fill=OCHRE_RED)

    c.multiline(74, 336,
                "模型附带判词：「第十一巡回上诉法院裁定，国际联程航空索赔时效在承运人未尽书面告知义务时依《蒙特利尔公约》顺延……」",
                get_font("serif", 26), 1052, fill=INK, line_gap=10)

    c.card((74, 466, 1126, 600), radius=10, fill=BG_WARM, outline=BORDER, width=1.5)
    c.multiline(98, 484,
                "[!] 高迷惑性信号：航司真实 · F.3d 格式逼真 · 术语严丝合缝\n"
                "（二次追问时，模型甚至顺畅编造出带法官签名的整份假判决书！）",
                get_font("reg", 25), 1004, fill=MUTED, line_gap=10)

    # 连接箭头
    c.arrow((600, 626), (600, 722), fill=OCHRE_RED, width=4.2)
    c.pill((600, 672), "交叉检索官方判例库（Westlaw / PACER 卷宗）",
           font=get_font("bold", 25), fill=SLATE_BLUE, text_fill=BG_PAPER, pad_x=20, pad_y=6)

    # 下卡：官方核验结果单
    c.card((44, 726, 1156, 1326), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.card((46, 728, 1154, 792), radius=14, fill="#F3DDD9", outline=None, width=0)
    c.text((74, 760), "◆ 联邦法院官方卷宗库核验回执（Official Docket Audit）",
           font=get_font("bold", 26), fill=OCHRE_RED, anchor="lm")

    audit_rows = [
        ("核验 ① 案名：", "第十一巡回法院档案从未存在 Varghese 诉南航一案 → 纯属虚构！"),
        ("核验 ② 卷号：", "《F.3d》925 卷 1339 页实载完全不同的民事裁定，与本案无关！"),
        ("核验 ③ 案号：", "核对 PACER 卷宗后，确认整段引文与判词系无中生有捏造！"),
    ]
    ay = 824
    for k_lbl, v_lbl in audit_rows:
        c.text((74, ay), k_lbl, font=get_font("bold", 25), fill=OCHRE_RED)
        ay = c.multiline(254, ay, v_lbl, get_font("reg", 25), 872, fill=INK, line_gap=9) + 26

    c.card((74, 1084, 726, 1296), radius=12, fill=BG_PAPER, outline=OCHRE_RED, width=3.0)
    c.text((400, 1138), "RECORD NOT FOUND / 查无此案",
           font=get_font("monobold", 27), fill=OCHRE_RED, anchor="mm")
    c.text((400, 1194), "判定：概率拼接生成的虚构判例（AI 幻觉）",
           font=get_font("bold", 24), fill=INK, anchor="mm")
    c.text((400, 1244), "后果：涉事律师未核验提交，被法院罚款训诫",
           font=get_font("reg", 24), fill=MUTED, anchor="mm")

    c.card((750, 1084, 1126, 1296), radius=12, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.0)
    c.text((938, 1122), "✓ 引用核验铁律", font=get_font("bold", 25), fill=SLATE_BLUE, anchor="mm")
    c.multiline(774, 1160,
                "1. 必查 DOI / 真案号\n2. 必核卷期与原文页码\n3. 不拿追问当核验",
                get_font("bold", 24), 332, fill=INK, line_gap=10)

    return c.save("v1_fig08a_case_audit.png")


# ============================================================================
# 14. v1_fig08b_pollution_loop.png (1200x1320, half)
# ============================================================================
def build_v1_fig08b_pollution_loop():
    W, H = 1200, 1320
    c = HiResCanvas(W, H, bg=BG_PAPER)

    c.text((44, 24), "互联网“合成幻觉 → 爬虫 → 交叉确证”闭环",
           font=get_font("bold", 32), fill=INK)

    loop_nodes = [
        ((44, 96, 560, 344), "① 模型顺畅编造失实事实", AMBER, AMBER_TINT,
         "无权威检索约束下，按语感高概率拼接看似精确的假数字、假引文。"),
        ((640, 96, 1156, 344), "② 自媒体批量洗稿分发", OCHRE_RED, OCHRE_RED_TINT,
         "内容农场未经核查，将失实文稿一键分发至数十个资讯平台。"),
        ((640, 504, 1156, 752), "③ 引擎索引与爬虫收录", SLATE_BLUE, SLATE_BLUE_TINT,
         "同源假文被搜索引擎收录，并混入下一轮大模型抓取语料池。"),
        ((44, 504, 560, 752), "④ 二次检索造“多源”假象", OCHRE_RED, "#F7E6E3",
         "联网搜到多篇口径一致网页，误以为“交叉印证”，实则同源幻觉！"),
    ]

    for nbox, ntitle, ncol, nbg, ndesc in loop_nodes:
        nx0, ny0, nx1, ny1 = nbox
        c.card(nbox, radius=16, fill=nbg, outline=ncol, width=2.2)
        c.text(((nx0 + nx1) / 2, ny0 + 38), ntitle, font=get_font("bold", 26), fill=ncol, anchor="mm")
        c.line([(nx0 + 22, ny0 + 70), (nx1 - 22, ny0 + 70)], fill=ncol, width=1.5)
        c.multiline(nx0 + 24, ny0 + 92, ndesc, get_font("reg", 25), (nx1 - nx0) - 48, fill=INK, line_gap=10)

    c.circle((600, 424), 76, fill=BG_PAPER, outline=OCHRE_RED, width=2.8)
    c.text((600, 404), "同源回声室", font=get_font("bold", 25), fill=OCHRE_RED, anchor="mm")
    c.text((600, 444), "污染放大环", font=get_font("bold", 24), fill=INK, anchor="mm")

    c.arrow((562, 220), (636, 220), fill=OCHRE_RED, width=4.0)
    c.arrow((898, 346), (898, 500), fill=SLATE_BLUE, width=4.0)
    c.arrow((638, 628), (564, 628), fill=OCHRE_RED, width=4.0)
    c.arrow((302, 502), (302, 348), fill=AMBER, width=4.0)
    c.text((284, 424), "回流污染\n后续问答", font=get_font("bold", 25), fill=OCHRE_RED, anchor="rm")

    # 底部破局阻断准则
    c.card((44, 816, 1156, 1282), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.4)
    c.pill((600, 864), "◆ 破局阻断准则：穿透网文，直抵一手权威根信源",
           font=get_font("bold", 26), fill=AMBER, text_fill=BG_PAPER, pad_x=22, pad_y=7)

    breakers = [
        ("• 穿透转载溯源：", "50 篇自媒体口径一致只算 0 个独立证据，必查共同原始出处。"),
        ("• 只认一手机构库：", "论文核查 DOI / arXiv，法规核查官方库，数据核查统计年鉴原表。"),
        ("• 生成与核验分离：", "大模型仅作启发与润色，确定性检索与人工原文比对负责事实签字。"),
    ]
    by = 928
    for bk_t, bk_d in breakers:
        c.text((74, by), bk_t, font=get_font("bold", 26), fill=AMBER_DEEP)
        by = c.multiline(306, by, bk_d, get_font("reg", 25), 820, fill=INK, line_gap=9) + 24

    return c.save("v1_fig08b_pollution_loop.png")


SPLIT_BUILDERS = [
    build_v1_fig03a_moe_routing,
    build_v1_fig03b_moe_params,
    build_v1_fig04a_niah_heatmap,
    build_v1_fig04b_lost_middle_u,
    build_v1_fig05a_openweight_growth,
    build_v1_fig05b_qwen_vram_tiers,
    build_v1_fig05c_lang_token_ratio,
    build_v1_fig05d_inflation_cost,
    build_v1_fig06a_voice_latency,
    build_v1_fig06b_av_joint_sync,
    build_v1_fig07a_agent_loop,
    build_v1_fig07b_audit_log_compare,
    build_v1_fig08a_case_audit,
    build_v1_fig08b_pollution_loop,
]


def main():
    print(f"开始在 {OUT_DIR} 生成全部 {len(SPLIT_BUILDERS)} 张上册独立拆图...")
    for idx, fn in enumerate(SPLIT_BUILDERS, 1):
        p = fn()
        with Image.open(p) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (0, 0))
            kb = p.stat().st_size / 1024.0
        print(f"[{idx:02d}/{len(SPLIT_BUILDERS):02d}] {p.name:<34s} | {w:4d}x{h:<4d} px | DPI={dpi[0]:.0f} | {kb:6.1f} KB")
    print("全部 14 张上册独立拆图生成完毕！")


if __name__ == "__main__":
    main()
