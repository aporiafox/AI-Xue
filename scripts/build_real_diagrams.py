# -*- coding: utf-8 -*-
"""
人教版理工与通识教科书（AI学教材 上下册）
19 张出版级 300 DPI 科学图表、核心架构图与实证对照图生成脚本
"""

import io
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ============================================================================
# 全局出版印刷色板与字体规范（暖纸底无缝融入 · 双册严格分色）
# ============================================================================
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG_PAPER   = "#FFFDF9"   # 教科书暖纸面底色（全画布无缝外底）
BG_CARD    = "#FFFFFF"   # 局部极简内框白底
BG_WARM    = "#F7F3EA"   # 极淡暖纸底

# 暖炭墨灰中性色板
INK        = "#23211F"   # 暖炭黑正文
MUTED      = "#5F5850"   # 次级暖灰说明字
SUBTLE     = "#857D73"   # 辅助浅灰字
BORDER     = "#D5CBB8"   # 暖灰边框

# 上册主视觉色：琥珀金系
AMBER      = "#8C5E22"   # 琥珀主色
AMBER_MID  = "#C4934B"   # 琥珀中调
AMBER_TINT = "#F7F0E2"   # 淡琥珀底色
AMBER_DEEP = "#664215"   # 深琥珀强调

# 下册主视觉色：科教青蓝系
BLUE       = "#2C6485"   # 青蓝主色
BLUE_MID   = "#5A93B5"   # 青蓝中调
BLUE_TINT  = "#EBF2F7"   # 淡青蓝底色
BLUE_DEEP  = "#1E465E"   # 深青蓝强调

# 克制对比辅助色（正反对比 / 异构区分 / 异常盲区）
SLATE_BLUE      = "#3B6980"
SLATE_BLUE_MID  = "#6E95A8"
SLATE_BLUE_TINT = "#EDF3F7"

OCHRE_RED       = "#A84A3E"
OCHRE_RED_MID   = "#C97A70"
OCHRE_RED_TINT  = "#FAF0EE"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "Segoe UI Symbol", "SimHei"],
    "axes.unicode_minus": False,
    "mathtext.fontset": "stix",
    "figure.facecolor": BG_PAPER,
    "savefig.facecolor": BG_PAPER,
    "axes.facecolor": BG_PAPER,
    "axes.edgecolor": "#A89F90",
    "axes.linewidth": 1.2,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "grid.color": "#E6DFD2",
    "grid.linestyle": "--",
    "grid.linewidth": 0.85,
})

FONT_DIR = Path(r"C:\Windows\Fonts")
_FONT_CACHE = {}
_GLYPH_SUPPORT_CACHE = {}
_NOTDEF_CACHE = {}


def get_font(kind="reg", size=28):
    sz = int(round(size))
    key = (kind, sz)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    mapping = {
        "reg": "msyh.ttc",
        "bold": "msyhbd.ttc",
        "mono": "consola.ttf",
        "monobold": "consolab.ttf",
        "serif": "simsun.ttc",
        "italic": "timesi.ttf",
        "times": "times.ttf",
        "sym": "seguisym.ttf",
    }
    fpath = FONT_DIR / mapping.get(kind, "msyh.ttc")
    if not fpath.exists():
        fpath = FONT_DIR / "msyh.ttc"
    font = ImageFont.truetype(str(fpath), sz)
    font._agy_key = key
    _FONT_CACHE[key] = font
    return font


def _has_glyph(font, ch):
    if ch.isspace():
        return True
    fkey = getattr(font, "_agy_key", id(font))
    ck = (fkey, ch)
    if ck in _GLYPH_SUPPORT_CACHE:
        return _GLYPH_SUPPORT_CACHE[ck]
    if fkey not in _NOTDEF_CACHE:
        im0 = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im0).text((8, 8), "\ufffe", font=font, fill=255)
        _NOTDEF_CACHE[fkey] = im0.tobytes()
    im = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(im).text((8, 8), ch, font=font, fill=255)
    ok = (im.tobytes() != _NOTDEF_CACHE[fkey])
    _GLYPH_SUPPORT_CACHE[ck] = ok
    return ok


def split_font_runs(txt, font):
    txt = txt.replace("\ufe0f", "")
    if not txt:
        return []
    fkey = getattr(font, "_agy_key", ("reg", 24))
    sz = fkey[1]
    is_bold = "bold" in fkey[0]
    cjk_font = get_font("bold" if is_bold else "reg", sz)
    sym_font = get_font("sym", sz)
    runs = []
    cur_s = ""
    cur_f = None
    for ch in txt:
        if _has_glyph(font, ch):
            f_use = font
        elif _has_glyph(cjk_font, ch):
            f_use = cjk_font
        else:
            f_use = sym_font
        if cur_f is None or f_use is cur_f:
            cur_s += ch
            cur_f = f_use
        else:
            runs.append((cur_s, cur_f))
            cur_s = ch
            cur_f = f_use
    if cur_s:
        runs.append((cur_s, cur_f))
    return runs


def hex_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(alpha))


class HiResCanvas:
    """2x 矢量超采样抗锯齿 + 原生高锐度中英混排画布（输出 300 DPI PNG，无阴影暖纸融合）"""

    def __init__(self, width, height, bg=BG_PAPER):
        self.w = int(width)
        self.h = int(height)
        self.bg = bg
        self.img = Image.new("RGBA", (self.w, self.h), hex_rgba(bg, 255))
        self.vec = Image.new("RGBA", (self.w * 2, self.h * 2), (0, 0, 0, 0))
        self.vdraw = ImageDraw.Draw(self.vec)
        self._dirty = False

    def flush(self):
        if self._dirty:
            bb = self.vec.getbbox()
            if bb is not None:
                x0 = max(0, (bb[0] // 2) - 2)
                y0 = max(0, (bb[1] // 2) - 2)
                x1 = min(self.w, ((bb[2] + 1) // 2) + 2)
                y1 = min(self.h, ((bb[3] + 1) // 2) + 2)
                crop_vec = self.vec.crop((x0 * 2, y0 * 2, x1 * 2, y1 * 2))
                smooth = crop_vec.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
                self.img.alpha_composite(smooth, dest=(x0, y0))
                self.vdraw.rectangle([x0 * 2, y0 * 2, x1 * 2, y1 * 2], fill=(0, 0, 0, 0))
            self._dirty = False

    @property
    def draw(self):
        self.flush()
        return ImageDraw.Draw(self.img)

    def card(self, box, radius=14, fill=BG_CARD, outline=BORDER, width=1.8, shadow=False, shadow_offset=(0, 4)):
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        if shadow:
            self.flush()
            sx, sy = shadow_offset
            pad = 20
            bx0 = max(0, x0 + sx - pad)
            by0 = max(0, y0 + sy - pad)
            bx1 = min(self.w, x1 + sx + pad)
            by1 = min(self.h, y1 + sy + pad)
            sh = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
            sdraw = ImageDraw.Draw(sh)
            sdraw.rounded_rectangle(
                [x0 + sx - bx0, y0 + sy - by0, x1 + sx - bx0, y1 + sy - by0],
                radius=radius,
                fill=(35, 33, 31, 18),
            )
            sh = sh.filter(ImageFilter.GaussianBlur(radius=6))
            self.img.alpha_composite(sh, dest=(bx0, by0))
        self.vdraw.rounded_rectangle(
            [x0 * 2, y0 * 2, x1 * 2, y1 * 2],
            radius=radius * 2,
            fill=hex_rgba(fill) if fill else None,
            outline=hex_rgba(outline) if outline else None,
            width=int(width * 2),
        )
        self._dirty = True

    def line(self, pts, fill=INK, width=3, dashed=False, dash_len=14, gap_len=9):
        if not dashed:
            pts2 = [(p[0] * 2, p[1] * 2) for p in pts]
            self.vdraw.line(pts2, fill=hex_rgba(fill), width=int(width * 2), joint="curve")
        else:
            for i in range(len(pts) - 1):
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                dist = math.hypot(x1 - x0, y1 - y0)
                if dist < 1e-3:
                    continue
                ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
                cur = 0.0
                while cur < dist:
                    nxt = min(dist, cur + dash_len)
                    self.vdraw.line(
                        [(x0 + ux * cur) * 2, (y0 + uy * cur) * 2, (x0 + ux * nxt) * 2, (y0 + uy * nxt) * 2],
                        fill=hex_rgba(fill),
                        width=int(width * 2),
                    )
                    cur += dash_len + gap_len
        self._dirty = True

    def bezier(self, p0, p1, p2, p3, fill=INK, width=3, steps=48):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
            pts.append((x * 2, y * 2))
        self.vdraw.line(pts, fill=hex_rgba(fill), width=int(width * 2), joint="curve")
        self._dirty = True

    def arrow(self, p0, p1, fill=INK, width=3, head_len=16, head_w=10, dashed=False):
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 1e-3:
            return
        ux, uy = dx / dist, dy / dist
        shaft_end = (x1 - ux * (head_len * 0.72), y1 - uy * (head_len * 0.72))
        self.line([p0, shaft_end], fill=fill, width=width, dashed=dashed)
        px, py = -uy, ux
        bx, by = x1 - ux * head_len, y1 - uy * head_len
        tri = [
            (x1 * 2, y1 * 2),
            ((bx + px * head_w) * 2, (by + py * head_w) * 2),
            ((bx - px * head_w) * 2, (by - py * head_w) * 2),
        ]
        self.vdraw.polygon(tri, fill=hex_rgba(fill))
        self._dirty = True

    def circle(self, center, r, fill=BG_CARD, outline=INK, width=2.5):
        cx, cy = center
        self.vdraw.ellipse(
            [(cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2],
            fill=hex_rgba(fill) if fill else None,
            outline=hex_rgba(outline) if outline else None,
            width=int(width * 2),
        )
        self._dirty = True

    def measure_text(self, txt, font):
        d = self.draw
        runs = split_font_runs(txt, font)
        w = sum(d.textlength(s, font=f) for s, f in runs)
        bb = d.textbbox((0, 0), "国Ag", font=font)
        return w, (bb[3] - bb[1])

    def text(self, pos, txt, font=None, fill=INK, anchor="la"):
        if font is None:
            font = get_font("reg", 26)
        d = self.draw
        runs = split_font_runs(txt, font)
        if not runs:
            return
        if len(runs) == 1 and runs[0][1] is font:
            d.text(pos, runs[0][0], font=font, fill=hex_rgba(fill), anchor=anchor)
            return
        total_w = sum(d.textlength(s, font=f) for s, f in runs)
        h_align = anchor[0] if len(anchor) >= 1 else "l"
        v_align = anchor[1] if len(anchor) >= 2 else "a"
        if h_align == "l":
            cur_x = float(pos[0])
        elif h_align == "m":
            cur_x = float(pos[0]) - total_w / 2.0
        elif h_align == "r":
            cur_x = float(pos[0]) - total_w
        else:
            cur_x = float(pos[0])

        bb_ref = d.textbbox((0, 0), "国Ag", font=font)
        h_ref = bb_ref[3] - bb_ref[1]
        if v_align == "m":
            cy = float(pos[1])
        elif v_align == "b" or v_align == "d":
            cy = float(pos[1]) - h_ref / 2.0
        else:
            cy = float(pos[1]) + (bb_ref[1] + bb_ref[3]) / 2.0

        rgba = hex_rgba(fill)
        for s, f in runs:
            d.text((cur_x, cy), s, font=f, fill=rgba, anchor="lm")
            cur_x += d.textlength(s, font=f)

    def pill(self, center_or_lt, txt, font=None, fill=AMBER, text_fill="#FFFFFF",
             outline=None, pad_x=16, pad_y=7, radius=13, centered=True, outline_w=2):
        if font is None:
            font = get_font("bold", 24)
        tw, th = self.measure_text(txt, font)
        bw, bh = tw + pad_x * 2, th + pad_y * 2
        if centered:
            cx, cy = center_or_lt
            x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
        else:
            x0, y0 = center_or_lt
            x1, y1 = x0 + bw, y0 + bh
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.card((x0, y0, x1, y1), radius=radius, fill=fill, outline=outline, width=outline_w, shadow=False)
        self.text((cx, cy), txt, font=font, fill=text_fill, anchor="mm")
        return (x0, y0, x1, y1)

    def wrap_lines(self, txt, font, max_w):
        txt = txt.replace("\ufe0f", "")
        paragraphs = txt.split("\n")
        out = []
        for para in paragraphs:
            if not para:
                out.append("")
                continue
            cur = ""
            i = 0
            n = len(para)
            while i < n:
                if para[i].isascii() and (para[i].isalnum() or para[i] in "_-./:=<>"):
                    j = i
                    while j < n and para[j].isascii() and (para[j].isalnum() or para[j] in "_-./:=<>"):
                        j += 1
                    token = para[i:j]
                    i = j
                else:
                    token = para[i]
                    i += 1
                cand = cur + token
                cw, _ = self.measure_text(cand, font)
                if cw <= max_w or not cur:
                    cur = cand
                else:
                    out.append(cur.rstrip())
                    cur = token.lstrip()
            if cur:
                out.append(cur)
        return out

    def multiline(self, x, y, txt, font, max_w, fill=INK, line_gap=10, draw_it=True):
        lines = self.wrap_lines(txt, font, max_w)
        d = self.draw
        cur_y = y
        sample_bb = d.textbbox((0, 0), "国Ag", font=font)
        line_h = sample_bb[3] - sample_bb[1]
        for ln in lines:
            if ln == "":
                cur_y += int(line_h * 0.50)
                continue
            if draw_it:
                self.text((x, cur_y), ln, font=font, fill=fill, anchor="la")
            cur_y += line_h + line_gap
        return cur_y - line_gap if lines else y

    def paste_mpl(self, fig, pos=(0, 0), dpi=300):
        self.flush()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=dpi, transparent=True)
        plt.close(fig)
        buf.seek(0)
        sub = Image.open(buf).convert("RGBA")
        self.img.alpha_composite(sub, dest=(int(pos[0]), int(pos[1])))

    def save(self, filename):
        self.flush()
        out_path = OUT_DIR / filename
        rgb = Image.new("RGB", (self.w, self.h), hex_rgba(self.bg)[:3])
        rgb.paste(self.img, mask=self.img.split()[3])
        rgb.save(out_path, format="PNG", dpi=(300, 300))
        return out_path


def style_ax(ax, title=None, xlabel=None, ylabel=None, grid_axis="both",
             title_size=13.5, label_size=12.5, tick_size=11.5):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#968D80")
    ax.spines["bottom"].set_color("#968D80")
    ax.spines["left"].set_linewidth(1.3)
    ax.spines["bottom"].set_linewidth(1.3)
    if grid_axis:
        ax.grid(True, axis=grid_axis, alpha=0.65, color="#E4DED2", linestyle="--", linewidth=0.9)
        ax.set_axisbelow(True)
    if title:
        ax.set_title(title, fontsize=title_size, fontweight="bold", pad=10, color=INK)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=label_size, labelpad=7, color=INK)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=label_size, labelpad=7, color=INK)
    ax.tick_params(labelsize=tick_size)


# ============================================================================
# 图 1: v1_fig00_model_phylogeny.png —— 2017—2026 基座大模型技术演进树（上册 · 琥珀主调）
# ============================================================================
def build_v1_fig00():
    W, H = 2800, 1760
    c = HiResCanvas(W, H)

    # 紧凑右上角图例条（无顶部大标题横幅，释放空间）
    c.card((1910, 22, 2744, 90), radius=12, fill=BG_WARM, outline=BORDER, width=1.6)
    c.pill((2046, 56), "闭源商业模型", font=get_font("bold", 24), fill=SLATE_BLUE, pad_x=16, pad_y=6)
    c.pill((2330, 56), "开放权重模型", font=get_font("bold", 24), fill=AMBER, pad_x=16, pad_y=6)
    c.pill((2600, 56), "架构原点", font=get_font("bold", 24), fill=AMBER_DEEP, pad_x=16, pad_y=6)

    years = list(range(2017, 2027))
    x_left, x_right = 230, 2490
    year_x = {yr: x_left + (yr - 2017) * (x_right - x_left) / 9.0 for yr in years}

    def yr_to_x(y_float):
        return x_left + (y_float - 2017.0) * (x_right - x_left) / 9.0

    # 年份坐标顶栏
    c.card((56, 108, 2744, 168), radius=10, fill=BG_WARM, outline=BORDER, width=1.4)
    for yr in years:
        xv = year_x[yr]
        c.line([(xv, 168), (xv, 1728)], fill="#E6DFD2", width=1.6, dashed=True, dash_len=8, gap_len=8)
        c.text((xv, 138), str(yr), font=get_font("bold", 28),
               fill=AMBER if yr in (2017, 2022, 2025) else INK, anchor="mm")

    # 三大路线泳道（极简无阴影微色调带）
    c.card((56, 184, 2744, 318), radius=12, fill=SLATE_BLUE_TINT, outline="#CCD9E2", width=1.3)
    c.text((80, 198), "分支 A · 双向编码器路线（Encoder-only：完形填空与语义表征）",
           font=get_font("bold", 24), fill=SLATE_BLUE)

    c.card((56, 334, 2744, 1546), radius=12, fill="#FCF9F2", outline="#E4DAC6", width=1.3)
    c.text((438, 350), "主干 B · 自回归解码器与推理主干（Decoder-only / 稀疏 MoE / 慢思考）",
           font=get_font("bold", 24), fill=AMBER)

    c.card((56, 1562, 2744, 1728), radius=12, fill=AMBER_TINT, outline="#DECBAE", width=1.3)
    c.text((438, 1578), "分支 C · 多模态扩散 DiT 分支（Diffusion Transformer：原生音画同源）",
           font=get_font("bold", 24), fill=AMBER_DEEP)

    lane_y = {
        "bert":     262,
        "gpt":      448,
        "claude":   572,
        "gemini":   700,
        "llama":    828,
        "qwen":     956,
        "glm":      1084,
        "kimi":     1212,
        "deepseek": 1396,
        "seedance": 1662,
    }

    lane_labels = {
        "gpt":      ("OpenAI · GPT/o", SLATE_BLUE),
        "claude":   ("Anthropic · Claude", SLATE_BLUE),
        "gemini":   ("Google · Gemini", SLATE_BLUE),
        "llama":    ("Meta · Llama", AMBER),
        "qwen":     ("阿里 · Qwen", AMBER),
        "glm":      ("智谱 · GLM", AMBER),
        "kimi":     ("月之暗面 · Kimi", SLATE_BLUE),
        "deepseek": ("深度求索 · DeepSeek", AMBER),
    }

    root_pt = (year_x[2017] + 15, 760)
    hub_x = yr_to_x(2017.75)

    # 1) Root -> BERT 分支
    b_start = (yr_to_x(2018.3), lane_y["bert"])
    c.bezier((245, 686), (245, 300), (b_start[0] - 120, lane_y["bert"]), b_start, fill=SLATE_BLUE, width=3.5)
    c.arrow(b_start, (yr_to_x(2023.4), lane_y["bert"]), fill=SLATE_BLUE, width=2.8, dashed=True)

    # 2) 主干 B 家族定义（y_off 用于近邻年份错峰防碰撞）
    # (year, pill_text, sub_text, color, y_off)
    families = {
        "gpt": [
            (2018.40, "GPT-1", "预训练+微调", SLATE_BLUE, 0),
            (2020.40, "GPT-3", "175B 少样本", SLATE_BLUE, 0),
            (2022.90, "ChatGPT", "RLHF 对话", SLATE_BLUE, 0),
            (2024.70, "o1", "慢思考推理", SLATE_BLUE, 0),
            (2026.05, "GPT-6.2", "全模态代理", SLATE_BLUE, 0),
        ],
        "claude": [
            (2023.15, "Claude 1", "宪法 AI", SLATE_BLUE, -18),
            (2023.88, "Claude 2.1", "200K 窗口", SLATE_BLUE, 22),
            (2024.55, "Claude 3.5", "代码与推理", SLATE_BLUE, -18),
            (2025.45, "Claude 4", "长程智能体", SLATE_BLUE, 12),
        ],
        "gemini": [
            (2024.15, "Gemini 1.5 Pro", "百万词元窗口", SLATE_BLUE, 0),
            (2025.30, "Gemini 2.5", "深度推理全模态", SLATE_BLUE, 0),
        ],
        "llama": [
            (2023.12, "Llama 1", "引爆开源", AMBER, -18),
            (2023.75, "Llama 2", "开放商用", AMBER, 22),
            (2024.58, "Llama 3.1", "405B 旗舰", AMBER, -18),
            (2025.35, "Llama 4", "原生多模态 MoE", AMBER, 16),
        ],
        "qwen": [
            (2023.65, "Qwen 1", "双语开源", AMBER, 0),
            (2024.65, "Qwen 2.5", "全尺寸矩阵", AMBER, 0),
            (2025.40, "Qwen 3", "混合思考生态", AMBER, 0),
        ],
        "glm": [
            (2022.60, "GLM-130B", "千亿双语底座", AMBER, 0),
            (2024.10, "GLM-4", "工具与长文本", SLATE_BLUE, 0),
            (2025.65, "GLM-4.5", "原生代理底座", AMBER, 0),
        ],
        "kimi": [
            (2023.80, "Kimi", "20万字长文", SLATE_BLUE, 0),
            (2025.02, "Kimi k1.5", "多模态推理", SLATE_BLUE, -22),
            (2025.58, "Kimi K2", "万亿 MoE", AMBER, 22),
            (2026.15, "Kimi K2.5", "百路集群", AMBER, -22),
        ],
    }

    # 绘制主干脊线
    c.line([root_pt, (hub_x, 760)], fill=AMBER, width=4.5)
    c.line([(hub_x, lane_y["gpt"]), (hub_x, lane_y["deepseek"])], fill=AMBER_MID, width=3.5)

    for key, nodes in families.items():
        ly = lane_y[key]
        first_x = yr_to_x(nodes[0][0])
        first_y = ly + nodes[0][4]
        c.bezier((hub_x, ly), (hub_x + 60, ly), (first_x - 60, first_y), (first_x, first_y), fill=BORDER, width=2.8)
        for idx in range(len(nodes) - 1):
            x_a = yr_to_x(nodes[idx][0])
            y_a = ly + nodes[idx][4]
            x_b = yr_to_x(nodes[idx + 1][0])
            y_b = ly + nodes[idx + 1][4]
            c.line([(x_a, y_a), (x_b, y_b)], fill=nodes[idx + 1][3], width=3.2)
        lbl_txt, lbl_col = lane_labels[key]
        c.text((hub_x + 16, ly - 34), lbl_txt, font=get_font("bold", 24), fill=lbl_col, anchor="lm")

    # DeepSeek 分支：V2 -> V3 & R1
    ly_ds = lane_y["deepseek"]
    x_v2 = yr_to_x(2024.30)
    x_v3 = yr_to_x(2024.98)
    x_r1 = yr_to_x(2025.08)
    y_v3 = 1344
    y_r1 = 1474
    c.bezier((hub_x, ly_ds), (hub_x + 60, ly_ds), (x_v2 - 60, ly_ds), (x_v2, ly_ds), fill=BORDER, width=2.8)
    c.text((hub_x + 16, ly_ds - 34), lane_labels["deepseek"][0], font=get_font("bold", 24), fill=AMBER, anchor="lm")
    c.bezier((x_v2 + 86, ly_ds - 6), (x_v2 + 120, ly_ds - 6), (x_v3 - 100, y_v3), (x_v3 - 82, y_v3), fill=AMBER, width=3.0)
    c.bezier((x_v2 + 86, ly_ds + 6), (x_v2 + 130, ly_ds + 6), (x_r1 - 110, y_r1), (x_r1 - 82, y_r1), fill=AMBER, width=3.0)
    c.arrow((x_v3, y_v3 + 24), (x_r1 - 14, y_r1 - 24), fill=AMBER, width=2.5, dashed=True)

    c.pill((x_v2, ly_ds - 6), "DeepSeek-V2", font=get_font("bold", 23), fill=AMBER, pad_x=14, pad_y=6, radius=12)
    c.text((x_v2, ly_ds + 34), "MLA+细粒度 MoE", font=get_font("reg", 23), fill=INK, anchor="mm")

    v3_box = c.pill((x_v3, y_v3), "DeepSeek-V3", font=get_font("bold", 23), fill=AMBER, pad_x=14, pad_y=6, radius=12)
    c.text((v3_box[2] + 14, y_v3), "671B / 激活 37B（2024.12）", font=get_font("reg", 23), fill=INK, anchor="lm")

    r1_box = c.pill((x_r1, y_r1), "DeepSeek-R1", font=get_font("bold", 23), fill=AMBER, pad_x=14, pad_y=6, radius=12)
    c.text((r1_box[2] + 14, y_r1), "纯 RL 涌现透明推理（2025.01）", font=get_font("bold", 23), fill=AMBER_DEEP, anchor="lm")

    # 3) 分支 C：多模态扩散 DiT 分支（Seedance 1.0 -> 2.0）
    ly_sd = lane_y["seedance"]
    x_sd1 = yr_to_x(2025.45)
    x_sd2 = yr_to_x(2026.18)
    c.line([(hub_x, lane_y["deepseek"]), (hub_x, ly_sd)], fill=AMBER_MID, width=3.0, dashed=True)
    c.line([(hub_x, ly_sd), (x_sd1, ly_sd)], fill=AMBER_MID, width=2.8, dashed=True)
    c.line([(x_sd1, ly_sd), (x_sd2, ly_sd)], fill=SLATE_BLUE, width=3.4)
    c.text((hub_x + 16, ly_sd - 30), "字节 · Seedance（多模态扩散 DiT：2025.5—2026.2）",
           font=get_font("bold", 24), fill=AMBER_DEEP, anchor="lm")
    c.pill((x_sd1, ly_sd - 6), "Seedance 1.0", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=14, pad_y=6, radius=12)
    c.text((x_sd1, ly_sd + 35), "高动态视频扩散", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.pill((x_sd2, ly_sd - 6), "Seedance 2.0", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=14, pad_y=6, radius=12)
    c.text((x_sd2, ly_sd + 35), "原生音画同源 DiT", font=get_font("reg", 23), fill=INK, anchor="mm")

    # 绘制 BERT 分支节点
    bert_nodes = [
        (2018.3, "BERT", "双向掩码预训练", AMBER),
        (2019.7, "RoBERTa / ALBERT", "双向表征优化", AMBER),
        (2021.7, "DeBERTa / BGE", "检索重排底座", AMBER),
    ]
    for idx in range(len(bert_nodes) - 1):
        c.line([(yr_to_x(bert_nodes[idx][0]), lane_y["bert"]),
                (yr_to_x(bert_nodes[idx + 1][0]), lane_y["bert"])], fill=AMBER, width=3.0)
    for yf, name, sub, col in bert_nodes:
        nx = yr_to_x(yf)
        c.pill((nx, lane_y["bert"] - 8), name, font=get_font("bold", 23), fill=col, pad_x=14, pad_y=6, radius=12)
        c.text((nx, lane_y["bert"] + 31), sub, font=get_font("reg", 23), fill=MUTED, anchor="mm")

    # 绘制主干 B 其余家族节点
    for key, nodes in families.items():
        ly = lane_y[key]
        for yf, name, sub, col, yoff in nodes:
            nx = yr_to_x(yf)
            ny = ly + yoff
            c.pill((nx, ny - 6), name, font=get_font("bold", 23), fill=col, pad_x=12, pad_y=5, radius=11)
            c.text((nx, ny + 33), sub, font=get_font("reg", 23), fill=INK, anchor="mm")

    # 绘制 2017 Transformer 架构原点核心卡片（置顶，无阴影）
    rx, ry = root_pt
    c.card((72, ry - 78, 376, ry + 78), radius=16, fill=AMBER_DEEP, outline=INK, width=2.4)
    c.text((224, ry - 40), "Transformer 原点", font=get_font("bold", 27), fill="#FFFFFF", anchor="mm")
    c.text((224, ry + 2), "Attention Is All You Need", font=get_font("italic", 23), fill="#FFF6E8", anchor="mm")
    c.text((224, ry + 42), "Vaswani et al. (2017)", font=get_font("reg", 23), fill="#F2DEC0", anchor="mm")

    return c.save("v1_fig00_model_phylogeny.png")


# ============================================================================
# 图 2: v1_fig01_transformer_arch.png —— Vaswani et al. (2017) 双栏架构图（上册 · 琥珀主调）
# ============================================================================
def build_v1_fig01():
    W, H = 2400, 1650
    c = HiResCanvas(W, H)

    # 左栏 Encoder N× (x: 160..1030, y: 360..1030)
    c.text((595, 314), "左栏：编码器（Encoder）", font=get_font("bold", 34), fill=AMBER, anchor="mm")
    c.card((160, 360, 1030, 1030), radius=20, fill=AMBER_TINT, outline=AMBER, width=2.6)
    c.pill((264, 404), "× N 层堆叠", font=get_font("bold", 24), fill=AMBER, pad_x=14, pad_y=6)

    # Encoder 内部模块 (x: 360..980)
    c.card((360, 845, 980, 975), radius=14, fill="#FFFFFF", outline=AMBER, width=2.2)
    c.text((670, 888), "多头自注意力（Multi-Head Attention）", font=get_font("bold", 26), fill=INK, anchor="mm")
    c.text((670, 936), "双向上下文全局互看（全序列同时交互）", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    c.card((360, 745, 980, 814), radius=12, fill="#FBF5E8", outline=AMBER_MID, width=2.0)
    c.text((670, 780), "残差连接与层归一化（Add & LayerNorm）", font=get_font("bold", 24), fill=INK, anchor="mm")

    c.card((360, 558, 980, 688), radius=14, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.2)
    c.text((670, 602), "逐位置前馈网络（FFN）", font=get_font("bold", 26), fill=INK, anchor="mm")
    c.text((670, 650), "两层线性变换 + 非线性激活提炼特征", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    c.card((360, 456, 980, 525), radius=12, fill="#FBF5E8", outline=AMBER_MID, width=2.0)
    c.text((670, 491), "残差连接与层归一化（Add & LayerNorm）", font=get_font("bold", 24), fill=INK, anchor="mm")

    # Encoder 底部输入流
    c.card((390, 1185, 950, 1268), radius=14, fill="#FFFFFF", outline=AMBER_MID, width=2.2)
    c.text((670, 1226), "输入词元嵌入（Input Embedding）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((670, 1322), "源序列词元输入  x₁, x₂, …, xₙ", font=get_font("bold", 25), fill=INK, anchor="mm")

    c.circle((670, 1106), 28, fill=BG_CARD, outline=INK, width=2.5)
    c.text((670, 1105), "+", font=get_font("bold", 32), fill=INK, anchor="mm")
    c.card((170, 1062, 515, 1150), radius=12, fill="#FFFFFF", outline=AMBER_MID, width=2.0)
    c.text((342, 1090), "位置编码", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.text((342, 1126), "Positional Encoding", font=get_font("reg", 23), fill=MUTED, anchor="mm")
    c.arrow((515, 1106), (640, 1106), fill=AMBER, width=3.0)

    # Encoder 纵向主轴箭头
    c.arrow((670, 1298), (670, 1270), fill=INK, width=3.2)
    c.arrow((670, 1185), (670, 1136), fill=INK, width=3.2)
    c.arrow((670, 1076), (670, 978), fill=INK, width=3.2)
    c.arrow((670, 845), (670, 816), fill=INK, width=3.2)
    c.arrow((670, 745), (670, 690), fill=INK, width=3.2)
    c.arrow((670, 558), (670, 527), fill=INK, width=3.2)

    # Encoder 残差虚线绕行 (x=260)
    c.line([(670, 1004), (260, 1004), (260, 780)], fill=AMBER, width=2.8, dashed=True)
    c.arrow((260, 780), (358, 780), fill=AMBER, width=2.8)
    c.line([(670, 718), (260, 718), (260, 491)], fill=AMBER, width=2.8, dashed=True)
    c.arrow((260, 491), (358, 491), fill=AMBER, width=2.8)
    c.pill((260, 892), "残差跳连", font=get_font("bold", 23), fill=BG_PAPER, text_fill=AMBER,
           outline=AMBER, pad_x=10, pad_y=5, radius=10, outline_w=1.8)

    # ---------------- 右栏 Decoder N× (x: 1310..2230, y: 278..1030) ----------------
    c.card((1310, 278, 2230, 1030), radius=20, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.6)
    c.text((1340, 316), "右栏：解码器（Decoder）", font=get_font("bold", 31), fill=SLATE_BLUE, anchor="lm")
    c.pill((2126, 316), "× N 层堆叠", font=get_font("bold", 24), fill=SLATE_BLUE, pad_x=14, pad_y=6)

    # Decoder 内部模块 (x: 1380..2050)
    c.card((1380, 875, 2050, 995), radius=14, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((1715, 915), "掩码多头自注意力（Masked Attention）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((1715, 960), "下三角因果掩码：严禁偷看未来未生成词元", font=get_font("reg", 23), fill=OCHRE_RED, anchor="mm")

    c.card((1380, 792, 2050, 850), radius=12, fill="#FBF5E8", outline=AMBER_MID, width=2.0)
    c.text((1715, 821), "残差连接与层归一化（Add & LayerNorm）", font=get_font("bold", 24), fill=INK, anchor="mm")

    c.card((1380, 646, 2050, 766), radius=14, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.text((1715, 686), "编码器—解码器交叉注意力（Cross-Attn）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((1715, 731), "Q 来自解码器，键值 (K, V) 来自左栏编码器", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    c.card((1380, 563, 2050, 621), radius=12, fill="#FBF5E8", outline=AMBER_MID, width=2.0)
    c.text((1715, 592), "残差连接与层归一化（Add & LayerNorm）", font=get_font("bold", 24), fill=INK, anchor="mm")

    c.card((1380, 440, 2050, 540), radius=14, fill="#FFFFFF", outline=SLATE_BLUE, width=2.2)
    c.text((1715, 472), "逐位置前馈神经网络（FFN）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((1715, 512), "非线性特征变换与知识提取", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    c.card((1380, 358, 2050, 416), radius=12, fill="#FBF5E8", outline=AMBER_MID, width=2.0)
    c.text((1715, 387), "残差连接与层归一化（Add & LayerNorm）", font=get_font("bold", 24), fill=INK, anchor="mm")

    # Decoder 顶部输出头
    c.card((1430, 180, 2000, 238), radius=12, fill="#FFFFFF", outline=SLATE_BLUE, width=2.0)
    c.text((1715, 209), "线性投影层（Linear 映射至词表 |V|）", font=get_font("bold", 24), fill=SLATE_BLUE, anchor="mm")

    c.card((1430, 100, 2000, 158), radius=12, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.text((1715, 129), "Softmax 归一化 → 下一词元 P(wₜ | w<ₜ)", font=get_font("bold", 24), fill=AMBER_DEEP, anchor="mm")
    c.arrow((1715, 100), (1715, 68), fill=AMBER, width=3.4)
    c.pill((1715, 40), "自回归采样输出下一词元 wₜ", font=get_font("bold", 24), fill=AMBER, pad_x=18, pad_y=6)

    # Decoder 底部输入流
    c.card((1430, 1185, 2000, 1268), radius=14, fill="#FFFFFF", outline=SLATE_BLUE_MID, width=2.2)
    c.text((1715, 1226), "输出词元嵌入（Output Embedding）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((1715, 1322), "已生成词元序列（右移） y₁, …, yₜ₋₁", font=get_font("bold", 25), fill=INK, anchor="mm")

    c.circle((1715, 1106), 28, fill=BG_CARD, outline=INK, width=2.5)
    c.text((1715, 1105), "+", font=get_font("bold", 32), fill=INK, anchor="mm")
    c.card((1940, 1062, 2285, 1150), radius=12, fill="#FFFFFF", outline=SLATE_BLUE_MID, width=2.0)
    c.text((2112, 1090), "位置编码", font=get_font("bold", 24), fill=SLATE_BLUE, anchor="mm")
    c.text((2112, 1126), "Positional Encoding", font=get_font("reg", 23), fill=MUTED, anchor="mm")
    c.arrow((1940, 1106), (1745, 1106), fill=SLATE_BLUE, width=3.0)

    # Decoder 纵向主箭头
    c.arrow((1715, 1298), (1715, 1270), fill=INK, width=3.2)
    c.arrow((1715, 1185), (1715, 1136), fill=INK, width=3.2)
    c.arrow((1715, 1076), (1715, 997), fill=INK, width=3.2)
    c.arrow((1715, 875), (1715, 852), fill=INK, width=3.2)
    c.arrow((1715, 792), (1715, 768), fill=INK, width=3.2)
    c.arrow((1715, 646), (1715, 623), fill=INK, width=3.2)
    c.arrow((1715, 563), (1715, 542), fill=INK, width=3.2)
    c.arrow((1715, 440), (1715, 418), fill=INK, width=3.2)
    c.arrow((1715, 358), (1715, 240), fill=INK, width=3.2)
    c.arrow((1715, 180), (1715, 160), fill=INK, width=3.2)

    # Decoder 右侧残差跳连 (x=2140)
    for y_from, y_to in [(1012, 821), (780, 592), (552, 387)]:
        c.line([(1715, y_from), (2140, y_from), (2140, y_to)], fill=SLATE_BLUE, width=2.8, dashed=True)
        c.arrow((2140, y_to), (2052, y_to), fill=SLATE_BLUE, width=2.8)

    # Encoder -> Decoder 跨栏键值桥梁 (K, V)
    c.line([(670, 456), (670, 412), (1170, 412), (1170, 706)], fill=AMBER, width=4.2)
    c.arrow((1170, 706), (1378, 706), fill=AMBER, width=4.2)
    c.card((1026, 512, 1314, 610), radius=12, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.text((1170, 544), "跨栏传递 K, V", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.text((1170, 582), "编码器上下文记忆", font=get_font("reg", 23), fill=INK, anchor="mm")

    # 底部双路线分野对比横幅
    c.card((56, 1378, 1172, 1612), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((295, 1424), "BERT 双向理解路线（仅取左栏 Encoder）", font=get_font("bold", 24), fill=AMBER, pad_x=16, pad_y=6)
    c.multiline(86, 1468,
                "• 移除因果掩码，每个位置同时融合左右完整上下文（完形填空预训练）。\n"
                "• 擅长文本分类、语义向量检索与重排序判别任务。",
                font=get_font("reg", 24), max_w=1056, fill=INK, line_gap=11)

    c.card((1228, 1378, 2344, 1612), radius=16, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.2)
    c.pill((1535, 1424), "GPT 自回归生成路线（仅取右栏 Decoder）", font=get_font("bold", 24), fill=SLATE_BLUE, pad_x=16, pad_y=6)
    c.multiline(1258, 1468,
                "• 省去跨栏交叉注意力，保留严格下三角因果掩码，统一转化为“逐词接龙”。\n"
                "• 训练高度并行、天然契合开放式生成，构成主流大模型核心骨架。",
                font=get_font("reg", 24), max_w=1056, fill=INK, line_gap=11)

    return c.save("v1_fig01_transformer_arch.png")


# ============================================================================
# 图 3: v1_fig02_zeroshot_ui_compare.png —— 2×2 零样本对话性格对比（上册 · 琥珀/石青/赭红）
# ============================================================================
def build_v1_fig02():
    W, H = 2560, 1740
    c = HiResCanvas(W, H)

    # 顶部共享用户输入栏（无外部大标题）
    c.card((56, 26, 2504, 126), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((200, 76), "统一零样本提问", font=get_font("bold", 24), fill=AMBER, pad_x=18, pad_y=7)
    c.text((356, 76), "「熬夜赶完方案还是被否了，是不是我太笨？」", font=get_font("bold", 30), fill=INK, anchor="lm")
    c.text((2468, 76), "System Prompt = 空 | 默认温度", font=get_font("mono", 23), fill=MUTED, anchor="rm")

    cards = [
        (56,   154, 1256, 926),   # 左上 ChatGPT
        (1304, 154, 2504, 926),   # 右上 Claude
        (56,   954, 1256, 1708),  # 左下 Gemini
        (1304, 954, 2504, 1708),  # 右下 DeepSeek
    ]

    def make_ui_panel(box, brand, tag, accent, header_bg, avatar_txt):
        x0, y0, x1, y1 = box
        c.card(box, radius=18, fill=BG_CARD, outline=BORDER, width=2.0)
        c.card((x0 + 2, y0 + 2, x1 - 2, y0 + 82), radius=16, fill=header_bg, outline=None, width=0)
        c.line([(x0 + 2, y0 + 82), (x1 - 2, y0 + 82)], fill=BORDER, width=1.6)
        for idx, dc in enumerate([OCHRE_RED_MID, AMBER_MID, SLATE_BLUE_MID]):
            c.circle((x0 + 34 + idx * 24, y0 + 42), 7, fill=dc, outline=None, width=0)
        c.circle((x0 + 130, y0 + 42), 23, fill=accent, outline=None, width=0)
        c.text((x0 + 130, y0 + 42), avatar_txt, font=get_font("bold", 24), fill="#FFFFFF", anchor="mm")
        c.text((x0 + 166, y0 + 42), brand, font=get_font("bold", 30), fill=INK, anchor="lm")
        f_tag = get_font("bold", 23)
        tw, _ = c.measure_text(tag, f_tag)
        c.pill((x1 - 24 - (tw + 28) / 2, y0 + 42), tag, font=f_tag, fill=accent, pad_x=14, pad_y=6, radius=11)

    # 1. ChatGPT
    b1 = cards[0]
    make_ui_panel(b1, "ChatGPT", "共情定调 + 分点 + 追问闭环", SLATE_BLUE, SLATE_BLUE_TINT, "G")
    x, y, mw = b1[0] + 34, b1[1] + 104, (b1[2] - b1[0]) - 68
    y = c.multiline(x, y, "先深呼吸一下——通宵赶方案被拒换谁都会受挫，但这绝不是「你太笨」，而是预期口径尚未对齐——",
                    get_font("bold", 24), mw, fill=INK, line_gap=9) + 18
    c.text((x, y), "1. 方案被否的两类常见错位", font=get_font("bold", 25), fill=SLATE_BLUE)
    y += 38
    y = c.multiline(x + 12, y,
                    "• 隐性标尺未对齐：评审关注的成本上限或周期未提前锁定；\n"
                    "• 决策视角差异：执行层重细节完整，拍板人先看投入产出比。",
                    get_font("reg", 23), mw - 16, fill=INK, line_gap=8) + 18
    c.text((x, y), "2. 低成本返工三步法", font=get_font("bold", 25), fill=SLATE_BLUE)
    y += 38
    y = c.multiline(x + 12, y,
                    "• 剥离情绪提硬伤：把笼统“感觉不对”拆成可修改的具体条款；\n"
                    "• 半页骨架先对齐：重做前先发 3 条核心结论做 5 分钟确认。",
                    get_font("reg", 23), mw - 16, fill=INK, line_gap=8)
    c.card((x, b1[3] - 104, b1[2] - 34, b1[3] - 24), radius=12, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE_MID, width=1.6)
    c.multiline(x + 16, b1[3] - 90,
                "把对方的否决原话贴出来，我帮你拆成半页修改提纲——要试试吗？",
                get_font("bold", 23), mw - 32, fill=SLATE_BLUE, line_gap=6)

    # 2. Claude
    b2 = cards[1]
    make_ui_panel(b2, "Claude", "温润散文倾听 · 自然段落流", AMBER, AMBER_TINT, "C")
    x, y, mw = b2[0] + 34, b2[1] + 104, (b2[2] - b2[0]) - 68
    c.card((x - 6, y - 4, b2[2] - 28, b2[3] - 24), radius=14, fill="#FCF9F4", outline=BORDER, width=1.4)
    x += 16
    mw -= 32
    y += 14
    y = c.multiline(x, y,
                    "熬了一整夜的心血被直接否定，精力掏空后的委屈与自我怀疑非常真实。但在贴上“太笨”标签前，不妨先把「单次方案匹配度」和「个人能力」分开。",
                    get_font("reg", 24), mw, fill=INK, line_gap=11) + 22
    y = c.multiline(x, y,
                    "工作里的否决多半针对切入视角、资源边界或沟通时机，而非智力裁决。能在高压下独立搭出完整方案，本身就证明了你的整合力。",
                    get_font("reg", 24), mw, fill=INK, line_gap=11) + 22
    c.multiline(x, y,
                "先去好好睡一觉。等精神缓过来，若愿意聊聊对方具体说了哪句话，我们可以顺着反馈慢慢理清卡点。",
                get_font("reg", 24), mw, fill=AMBER_DEEP, line_gap=11)

    # 3. Gemini
    b3 = cards[2]
    make_ui_panel(b3, "Gemini", "热情赋能 · 星标多维发散清单", AMBER_DEEP, "#F4EEE3", "✦")
    x, y, mw = b3[0] + 34, b3[1] + 102, (b3[2] - b3[0]) - 68
    y = c.multiline(x, y,
                    "千万别这么想！能顶着压力熬夜把整套方案啃下来，恰恰证明你有超强的执行力与责任感！",
                    get_font("bold", 24.5), mw, fill=AMBER_DEEP, line_gap=9) + 18
    c.text((x, y), "★ 换个视角看这次“被否”", font=get_font("bold", 25), fill=INK)
    y += 38
    y = c.multiline(x + 12, y,
                    "• 初稿是探路石：很多好方案靠第一版试出决策者隐性需求！\n"
                    "• 疲劳放大效应：缺觉会让大脑把局部受挫误判为全盘否定！",
                    get_font("reg", 23), mw - 16, fill=INK, line_gap=8) + 18
    c.text((x, y), "★ 多维回血与破局清单", font=get_font("bold", 25), fill=INK)
    y += 38
    c.multiline(x + 12, y,
                "• ★【生理重启】立刻补觉，不在透支状态下盲目返工！\n"
                "• ★【AB 备选】下次准备“稳健保底 + 突破创新”双版本。\n"
                "• ★【快速原型】先发 5 行核心摘要确认方向，再铺细节！",
                get_font("reg", 23), mw - 16, fill=INK, line_gap=8)

    # 4. DeepSeek
    b4 = cards[3]
    make_ui_panel(b4, "DeepSeek", "<think> 内省条 + 概念凝练风", INK, "#EFECE5", "D")
    x, y, mw = b4[0] + 34, b4[1] + 102, (b4[2] - b4[0]) - 68

    c.card((x, y, b4[2] - 34, y + 132), radius=12, fill=BG_WARM, outline=BORDER, width=1.6)
    c.line([(x + 14, y + 16), (x + 14, y + 116)], fill=MUTED, width=4.0)
    c.text((x + 28, y + 12), "▾ 已深度思考（用时 6 秒）", font=get_font("bold", 23), fill=MUTED)
    c.multiline(x + 28, y + 48,
                "<think> 用户通宵被拒，先别灌鸡汤，帮他把否决点拆成可验证最小闭环…… </think>",
                get_font("reg", 23), mw - 42, fill=MUTED, line_gap=7)
    y += 148

    y = c.multiline(x, y,
                    "方案被否本质是决策锚点错位，建议按「锚点—颗粒度—最小闭环」止损：",
                    get_font("bold", 24), mw, fill=INK, line_gap=8) + 14

    c.card((x, y, b4[2] - 34, b4[3] - 24), radius=14, fill="#FAF8F3", outline=BORDER, width=1.6)
    cy = y + 18
    steps_ds = [
        ("1. 锁定真锚点", "追问硬约束：卡在预算红线、业务边界还是数据缺口？"),
        ("2. 压缩颗粒度", "停写长稿，压成「目标—抓手—产出」半页骨架。"),
        ("3. 最小验证闭环", "拿半页骨架找拍板人做 3 分钟校准后再铺细节。"),
    ]
    for st_title, st_desc in steps_ds:
        c.text((x + 18, cy), st_title, font=get_font("bold", 24), fill=SLATE_BLUE)
        cy = c.multiline(x + 230, cy, st_desc, get_font("reg", 23), mw - 248, fill=INK, line_gap=7) + 16

    return c.save("v1_fig02_zeroshot_ui_compare.png")


# ============================================================================
# 图 4: v1_fig03_moe_vs_dense.png —— Dense vs DeepSeek-V3 MoE 对比（上册 · 琥珀主调）
# ============================================================================
def build_v1_fig03_moe():
    W, H = 2560, 1340
    c = HiResCanvas(W, H)

    # 左面板 (a)（无外围大白框和阴影）
    c.text((64, 30), "(a) 单词元前向计算的参数激活路径对比", font=get_font("bold", 32), fill=INK)

    # 左子栏：稠密模型 Dense (x: 64..574, y: 92..1304)
    c.card((64, 92, 574, 1304), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED_MID, width=1.8)
    c.text((319, 136), "传统稠密模型（Dense）", font=get_font("bold", 28), fill=OCHRE_RED, anchor="mm")
    c.text((319, 178), "100% 参数全部强制激活", font=get_font("bold", 24), fill=MUTED, anchor="mm")

    c.pill((319, 1226), "输入词元隐状态 hₜ", font=get_font("bold", 24), fill=INK, pad_x=20, pad_y=7)
    c.card((96, 370, 542, 1040), radius=14, fill="#FFFFFF", outline=OCHRE_RED, width=2.2)
    c.text((319, 412), "单一巨型前馈网络（全量激活）", font=get_font("bold", 24), fill=OCHRE_RED, anchor="mm")

    # 3x3 大格子确保 23-24px 字号舒朗清晰
    for r in range(3):
        for col in range(3):
            bx0 = 118 + col * 138
            by0 = 462 + r * 184
            c.card((bx0, by0, bx0 + 124, by0 + 152), radius=11, fill=OCHRE_RED, outline="#7A3128", width=1.6)
            c.text((bx0 + 62, by0 + 52), f"参数块 {r*3+col+1}", font=get_font("bold", 24), fill="#FFFFFF", anchor="mm")
            c.text((bx0 + 62, by0 + 102), "激活 100%", font=get_font("reg", 23), fill="#FCE9E6", anchor="mm")

    c.arrow((319, 1192), (319, 1044), fill=OCHRE_RED, width=3.5)
    c.arrow((319, 370), (319, 286), fill=OCHRE_RED, width=3.5)
    c.pill((319, 250), "算力随总参数线性暴涨", font=get_font("bold", 23), fill=OCHRE_RED, pad_x=16, pad_y=6)

    # 右子栏：DeepSeek-V3 MoE (x: 604..1436, y: 92..1304)
    c.card((604, 92, 1436, 1304), radius=16, fill=AMBER_TINT, outline=AMBER_MID, width=1.8)
    c.text((1020, 136), "细粒度混合专家（DeepSeek-V3 MoE）", font=get_font("bold", 28), fill=AMBER_DEEP, anchor="mm")
    c.text((1020, 178), "总参数 671B · 单次仅激活 37B（5.5%）", font=get_font("bold", 24), fill=SLATE_BLUE, anchor="mm")

    c.pill((1020, 1226), "输入词元隐状态 hₜ（如数学/代码词元）", font=get_font("bold", 24), fill=INK, pad_x=20, pad_y=7)
    c.card((784, 1068, 1256, 1146), radius=14, fill="#FFFFFF", outline=AMBER, width=2.2)
    c.text((1020, 1107), "门控路由器（Router Top-K 选路）", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.arrow((1020, 1192), (1020, 1148), fill=INK, width=3.4)

    # 常驻共享专家 (x: 628..838, y: 455..975)
    c.card((628, 455, 838, 975), radius=14, fill="#FFFFFF", outline=SLATE_BLUE, width=2.2)
    c.text((733, 498), "共享专家", font=get_font("bold", 25), fill=SLATE_BLUE, anchor="mm")
    c.text((733, 536), "Shared", font=get_font("reg", 23), fill=MUTED, anchor="mm")
    c.card((648, 578, 818, 822), radius=12, fill=SLATE_BLUE, outline=SLATE_BLUE, width=1.8)
    c.text((733, 650), "通用语法", font=get_font("bold", 24), fill="#FFFFFF", anchor="mm")
    c.text((733, 696), "高频常识", font=get_font("bold", 24), fill="#FFFFFF", anchor="mm")
    c.text((733, 756), "常驻激活", font=get_font("reg", 23), fill="#E3EFF5", anchor="mm")
    c.text((733, 902), "保障基础\n语言流畅度", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    # 细粒度路由专家池 (x: 860..1412, y: 455..975) 4x3 共 12 个
    c.card((860, 455, 1412, 975), radius=14, fill="#FFFFFF", outline=AMBER, width=2.2)
    c.text((1136, 496), "路由专家池（256 选 8 稀疏激活）", font=get_font("bold", 24), fill=AMBER, anchor="mm")

    active_set = {(0, 2), (1, 1)}
    expert_centers = {}
    for r in range(3):
        for col in range(4):
            ex0 = 882 + col * 130
            ey0 = 542 + r * 140
            is_act = (r, col) in active_set
            fill_c = AMBER if is_act else "#F2EFE9"
            out_c = AMBER_DEEP if is_act else BORDER
            txt_c = "#FFFFFF" if is_act else MUTED
            c.card((ex0, ey0, ex0 + 116, ey0 + 114), radius=10, fill=fill_c, outline=out_c, width=2.0 if is_act else 1.4)
            idx_num = r * 4 + col + 1
            c.text((ex0 + 58, ey0 + 38), f"E{idx_num:02d}", font=get_font("bold", 24), fill=txt_c, anchor="mm")
            c.text((ex0 + 58, ey0 + 82), "★ 选中" if is_act else "休眠",
                   font=get_font("bold" if is_act else "reg", 23),
                   fill="#FFF5E2" if is_act else SUBTLE, anchor="mm")
            expert_centers[(r, col)] = (ex0 + 58, ey0 + 114, ex0 + 58, ey0)

    c.arrow((890, 1068), (733, 978), fill=SLATE_BLUE, width=3.2)
    for rc in active_set:
        cx_bot, _, _, _ = expert_centers[rc]
        c.arrow((1060, 1068), (cx_bot, 978), fill=AMBER, width=3.2)

    # 汇总相加 -> 输出
    c.circle((1020, 368), 30, fill=BG_CARD, outline=AMBER, width=2.6)
    c.text((1020, 367), "∑", font=get_font("bold", 30), fill=AMBER, anchor="mm")
    c.arrow((733, 455), (992, 378), fill=SLATE_BLUE, width=3.0)
    c.arrow((1136, 455), (1048, 378), fill=AMBER, width=3.0)
    c.arrow((1020, 338), (1020, 286), fill=AMBER, width=3.4)
    c.pill((1020, 250), "输出表征 yₜ（671B 知识 + 37B 算力）", font=get_font("bold", 23), fill=AMBER, pad_x=18, pad_y=6)

    # 右面板 (b): Matplotlib 柱状图
    c.text((1482, 30), "(b) 知识容量与单词元算力解耦实证", font=get_font("bold", 32), fill=INK)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.28, 6.02), dpi=200, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.20, right=0.96, top=0.92, bottom=0.11, hspace=0.58)

    models = ["小型稠密\n(37B)", "巨型稠密\n(671B)", "DeepSeek-V3\n(671B-A37B)"]
    x_pos = np.arange(len(models))

    cap_vals = [37, 671, 671]
    cap_cols = [SLATE_BLUE, OCHRE_RED_MID, AMBER]
    bars1 = ax1.bar(x_pos, cap_vals, width=0.46, color=cap_cols, edgecolor=INK, linewidth=1.0)
    style_ax(ax1, title="模型知识总容量（十亿参数 B）", ylabel="总参数 (B)",
             grid_axis="y", title_size=13.5, label_size=12.0, tick_size=11.0)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(models, fontsize=11.0)
    ax1.set_xlim(-0.55, 2.55)
    ax1.set_ylim(0, 880)
    for b, v in zip(bars1, cap_vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 28, f"{v}B",
                 ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=INK)

    flops_vals = [74, 1342, 74]
    flops_cols = [SLATE_BLUE, OCHRE_RED, AMBER]
    bars2 = ax2.bar(x_pos, flops_vals, width=0.46, color=flops_cols, edgecolor=INK, linewidth=1.0)
    style_ax(ax2, title="单词元激活计算量（GFLOPs）", ylabel="GFLOPs / 词元",
             grid_axis="y", title_size=13.5, label_size=12.0, tick_size=11.0)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(models, fontsize=11.0)
    ax2.set_xlim(-0.55, 2.55)
    ax2.set_ylim(0, 1780)
    labels2 = ["~74\n(全激活)", "~1342\n(全激活)", "~74 GFLOPs\n(省 94.5%)"]
    for b, v, lb in zip(bars2, flops_vals, labels2):
        ax2.text(b.get_x() + b.get_width() / 2, v + 45, lb, ha="center", va="bottom",
                 fontsize=11.0, fontweight="bold", color=AMBER_DEEP if "94.5%" in lb else INK)

    c.paste_mpl(fig, pos=(1468, 92), dpi=200)
    return c.save("v1_fig03_moe_vs_dense.png")


# ============================================================================
# 图 5: v1_fig03_r1_think_ui.png —— 闭源折叠黑盒 vs R1 <think> 内省流（上册）
# ============================================================================
def build_v1_fig03_r1():
    W, H = 2560, 1460
    c = HiResCanvas(W, H)

    # 顶部共享数学题栏（无外部大标题）
    c.card((56, 26, 2504, 126), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((186, 76), "统一组合推理题", font=get_font("bold", 24), fill=AMBER, pad_x=16, pad_y=6)
    c.text((342, 76), "「在 [1, 20] 内选出两个互异且有重合的长 4 闭区间，不计顺序共有多少种选法？」",
           font=get_font("bold", 26), fill=INK, anchor="lm")

    # 左栏：闭源折叠黑盒 (x: 56..1068, y: 156..1426)
    c.card((56, 156, 1068, 1426), radius=18, fill=BG_CARD, outline=BORDER, width=2.0)
    c.card((58, 158, 1066, 238), radius=16, fill=OCHRE_RED_TINT, outline=None, width=0)
    c.line([(58, 238), (1066, 238)], fill=BORDER, width=1.6)
    c.circle((108, 198), 21, fill=MUTED, outline=None, width=0)
    c.text((108, 198), "●", font=get_font("bold", 20), fill="#FFFFFF", anchor="mm")
    c.text((144, 198), "闭源商业推理模型", font=get_font("bold", 28), fill=INK, anchor="lm")
    c.pill((926, 198), "思维链折叠隐藏", font=get_font("bold", 23), fill=OCHRE_RED, pad_x=14, pad_y=6)

    c.card((96, 276, 480, 344), radius=12, fill="#F3F0EA", outline=BORDER, width=1.8)
    c.text((124, 310), "✦  Thought for 12s  ▸", font=get_font("bold", 25), fill=MUTED, anchor="lm")

    c.card((96, 372, 1028, 578), radius=14, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.0)
    c.text((122, 400), "[!] 黑盒不可审计区（原始思维链屏蔽）", font=get_font("bold", 25), fill=OCHRE_RED)
    c.multiline(122, 444,
                "• 仅返回耗时标签或润色摘要，隐藏中间试错与边界条件。\n"
                "• 若最终答案算错（如漏减越界项误得 64），无法定位逻辑断层。",
                get_font("reg", 23), 880, fill=INK, line_gap=10)

    c.line([(96, 616), (1028, 616)], fill=BORDER, width=1.6)
    c.text((96, 646), "模型最终输出：", font=get_font("bold", 25), fill=MUTED)
    c.multiline(96, 696,
                "合法闭区间形如 [a, a+4]，左端点 a ∈ {1, …, 16}，共 16 个。\n\n"
                "两区间重合当且仅当左端点距离满足 1 ≤ |a - b| ≤ 4。按间距 d = 1..4 统计无序对：\n"
                "  15 + 14 + 13 + 12 = 54（种）。\n\n"
                "答：共有 54 种选法。",
                get_font("reg", 24), 910, fill=INK, line_gap=12)

    c.card((96, 1254, 1028, 1388), radius=12, fill=BG_WARM, outline=BORDER, width=1.6)
    c.multiline(120, 1276,
                "教学局限：只展示“整理好的成品答案”，学习者难以察觉试错过程与边界验算方法。",
                get_font("reg", 23), 884, fill=MUTED, line_gap=9)

    # 右栏：DeepSeek-R1 透明 <think> (x: 1104..2504, y: 156..1426)
    c.card((1104, 156, 2504, 1426), radius=18, fill=BG_CARD, outline=AMBER, width=2.2)
    c.card((1106, 158, 2502, 238), radius=16, fill=AMBER_TINT, outline=None, width=0)
    c.line([(1106, 238), (2502, 238)], fill=AMBER_MID, width=1.6)
    c.circle((1156, 198), 22, fill=AMBER, outline=None, width=0)
    c.text((1156, 198), "R1", font=get_font("bold", 22), fill="#FFFFFF", anchor="mm")
    c.text((1194, 198), "DeepSeek-R1（开放权重推理模型）", font=get_font("bold", 28), fill=INK, anchor="lm")
    c.pill((2328, 198), "原始 <think> 完全公开", font=get_font("bold", 23), fill=AMBER, pad_x=14, pad_y=6)

    c.card((1144, 264, 1592, 326), radius=12, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE_MID, width=1.6)
    c.text((1168, 295), "◆ 已深度思考（用时 38 秒） ▾", font=get_font("bold", 24), fill=SLATE_BLUE, anchor="lm")
    c.pill((1694, 295), "<think>", font=get_font("monobold", 23), fill=SLATE_BLUE_TINT,
           text_fill=SLATE_BLUE, outline=SLATE_BLUE, pad_x=14, pad_y=5)

    # 引用内省框
    c.card((1144, 344, 2464, 962), radius=14, fill="#FAF8F3", outline=BORDER, width=1.5)
    c.card((1160, 362, 1170, 944), radius=4, fill=AMBER_MID, outline=None, width=0)

    tx, ty, tmw = 1192, 364, 1246
    ty = c.multiline(tx, ty,
                     "1. 审题：闭区间 [a, a+4] 满足 a+4 ≤ 20 ⇒ a ∈ {1,…,16}，共 16 个区间。\n"
                     "2. 初步试算：令 a < b，重合即 b - a ∈ {1, 2, 3, 4}。若每个起点都向右配 4 个，得 16 × 4 = 64 种……",
                     get_font("reg", 23), tmw, fill=INK, line_gap=10) + 16

    c.card((tx - 8, ty - 4, 2444, ty + 124), radius=10, fill=AMBER_TINT, outline=AMBER, width=1.8)
    c.multiline(tx + 10, ty + 10,
                "↻ 自我纠错回溯：不对！当 a 靠近右端（13..16）时，b = a + d 不能超过最大左端点 16，漏减了越界项！退回重算：",
                get_font("bold", 23), tmw - 22, fill=AMBER_DEEP, line_gap=10)
    ty += 142

    c.multiline(tx, ty,
                "3. 按间距分类：d = 1..4 分别对应 15, 14, 13, 12 对 → 15+14+13+12 = 54。\n"
                "4. 缩模验算：若总区间改 [1, 7]（共 3 个长 4 区间），两两重合 C(3,2)=3；公式 (3-1)+(3-2)=3 —— 验算一致！",
                get_font("reg", 23), tmw, fill=INK, line_gap=10)

    c.pill((1208, 992), "</think>", font=get_font("monobold", 23), fill=SLATE_BLUE_TINT,
           text_fill=SLATE_BLUE, outline=SLATE_BLUE, pad_x=14, pad_y=5)
    c.text((1296, 992), "↑ 内省验算结束，输出精炼正式解答 ↓", font=get_font("bold", 23), fill=SLATE_BLUE, anchor="lm")

    c.card((1144, 1028, 2464, 1388), radius=14, fill="#FFFFFF", outline=SLATE_BLUE, width=2.0)
    c.text((1174, 1054), "正式解答：", font=get_font("bold", 26), fill=SLATE_BLUE)
    c.multiline(1174, 1098,
                "设闭区间为 [a, a+4] 与 [b, b+4]（1 ≤ a < b ≤ 16）。重合当且仅当 d = b - a ∈ {1, 2, 3, 4}。\n"
                "对每个间距 d，a 有 (16 - d) 种取法，故总数为 15 + 14 + 13 + 12 = 54（种）。",
                get_font("reg", 24), 1260, fill=INK, line_gap=11)
    c.pill((1804, 1344), "✓ 审计价值：假设、越界纠错与缩模验算全程透明可复核", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=20, pad_y=6)

    return c.save("v1_fig03_r1_think_ui.png")


# ============================================================================
# 图 6: v1_fig04_niah_and_lost_middle.png —— 大海捞针 & Lost in the Middle（上册）
# ============================================================================
def build_v1_fig04():
    fig = plt.figure(figsize=(10.6, 5.25), dpi=300, facecolor=BG_PAPER)

    gs = fig.add_gridspec(2, 2, width_ratios=[1.08, 1.05], height_ratios=[1.0, 1.0],
                          left=0.085, right=0.975, top=0.915, bottom=0.135, wspace=0.38, hspace=0.46)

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
            early_mat[r_i, c_i] = np.clip(98.0 - 59.0 * mid_pen * len_pen - 4.0 * cl + rng.normal(0, 1.1), 36.0, 99.5)

    opt_mat = np.clip(98.8 - 2.2 * np.outer(np.sin(np.pi * depths), ctxs ** 1.4) + rng.normal(0, 0.5, (9, 8)), 95.2, 100.0)

    ax_top = fig.add_subplot(gs[0, 0])
    ax_top.imshow(early_mat, aspect="auto", cmap=cmap_niah, vmin=35, vmax=100)
    ax_top.set_title("(a1) 早期窗口扩展：中段 40%–70% 召回塌陷", fontsize=13.2, fontweight="bold", pad=8, color=INK)
    ax_top.set_xticks(range(len(ctx_labels)))
    ax_top.set_xticklabels(ctx_labels, fontsize=10.5)
    ax_top.set_yticks([0, 2, 4, 6, 8])
    ax_top.set_yticklabels(depth_labels, fontsize=11.0)
    ax_top.set_ylabel("事实埋藏深度", fontsize=12.0)
    rect_collapse = mpatches.Rectangle((2.55, 2.6), 4.9, 3.6, fill=False, edgecolor="#6E2018",
                                       linewidth=1.8, linestyle="--")
    ax_top.add_patch(rect_collapse)
    ax_top.text(5.0, 4.4, "中段召回塌陷\n(38%–58%)", ha="center", va="center",
                fontsize=11.2, fontweight="bold", color="#FFFFFF",
                bbox=dict(boxstyle="round,pad=0.25", facecolor=OCHRE_RED, edgecolor="none", alpha=0.92))

    ax_bot = fig.add_subplot(gs[1, 0])
    im2 = ax_bot.imshow(opt_mat, aspect="auto", cmap=cmap_niah, vmin=35, vmax=100)
    ax_bot.set_title("(a2) 长窗口对齐优化后：4K–200K 稳健召回", fontsize=13.2, fontweight="bold", pad=8, color=INK)
    ax_bot.set_xticks(range(len(ctx_labels)))
    ax_bot.set_xticklabels(ctx_labels, fontsize=10.5)
    ax_bot.set_yticks([0, 2, 4, 6, 8])
    ax_bot.set_yticklabels(depth_labels, fontsize=11.0)
    ax_bot.set_xlabel("上下文总长度（词元数 Tokens）", fontsize=12.2)
    ax_bot.set_ylabel("事实埋藏深度", fontsize=12.0)
    ax_bot.text(4.0, 4.2, "全窗口召回 > 96%", ha="center", va="center",
                fontsize=11.5, fontweight="bold", color="#FFFFFF",
                bbox=dict(boxstyle="round,pad=0.28", facecolor=SLATE_BLUE, edgecolor="none", alpha=0.92))

    cbar = fig.colorbar(im2, ax=[ax_top, ax_bot], fraction=0.036, pad=0.03)
    cbar.set_label("大海捞针召回准确率 (%)", fontsize=12.0)
    cbar.ax.tick_params(labelsize=11.0)

    # 右图 (b): U 形位置曲线
    ax_u = fig.add_subplot(gs[:, 1])
    doc_pos = np.array([1, 3, 5, 8, 10, 11, 13, 15, 18, 20])
    acc_u = np.array([88.4, 78.5, 67.2, 56.4, 52.6, 52.1, 55.8, 63.5, 76.8, 86.2])
    acc_opt = np.array([91.5, 89.8, 88.6, 87.4, 86.9, 87.1, 87.8, 88.5, 90.1, 91.2])

    style_ax(ax_u,
             title="(b) 多文档问答 U 形位置曲线 (Liu et al., 2024)",
             xlabel="关键证据所在文档位置（首 → 中 → 尾）",
             ylabel="多文档阅读理解准确率 (%)",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    ax_u.axvspan(7.5, 14.5, color=OCHRE_RED_TINT, alpha=0.9, zorder=1)
    ax_u.axhline(55.5, color=MUTED, linestyle=":", linewidth=1.5, zorder=2, label="闭卷盲答基线 (~55.5%)")

    ax_u.plot(doc_pos, acc_opt, "-s", color=SLATE_BLUE, linewidth=2.3, markersize=5.5,
              label="长窗口重排/去偏模型", zorder=4)
    ax_u.plot(doc_pos, acc_u, "-o", color=OCHRE_RED, linewidth=2.8, markersize=6.5,
              label="典型长上下文模型 (U 形)", zorder=5)

    ax_u.annotate("首因效应\n首部 88.4%", xy=(1, 88.4), xytext=(1.8, 95.0),
                  fontsize=11.2, fontweight="bold", color=AMBER,
                  arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax_u.annotate("近因效应\n尾部 86.2%", xy=(20, 86.2), xytext=(13.6, 94.5),
                  fontsize=11.2, fontweight="bold", color=AMBER,
                  arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax_u.annotate("“迷失中间”谷底 (~52.1%)\n低于闭卷盲答基线", xy=(11, 52.1), xytext=(4.8, 39.2),
                  fontsize=11.2, fontweight="bold", color=OCHRE_RED,
                  bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFFFFF", edgecolor=OCHRE_RED, lw=1.2),
                  arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.5))

    ax_u.set_xlim(0.2, 21.0)
    ax_u.set_ylim(36, 105)
    ax_u.set_xticks([1, 5, 10, 15, 20])
    ax_u.set_xticklabels(["第1篇\n(0%首)", "第5篇\n(25%)", "第10篇\n(50%中)", "第15篇\n(75%)", "第20篇\n(100%尾)"], fontsize=11.0)
    ax_u.legend(loc="center", bbox_to_anchor=(0.52, 0.64), fontsize=10.8, frameon=True,
                facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v1_fig04_niah_and_lost_middle.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 7: v1_fig05_openweight_and_qwen_tiers.png —— 开放权重生态与 Qwen 显存阶梯（上册）
# ============================================================================
def build_v1_fig05():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 5.05), dpi=300, facecolor=BG_PAPER,
                                   gridspec_kw={"width_ratios": [0.95, 1.25], "wspace": 0.45})
    fig.subplots_adjust(left=0.075, right=0.975, top=0.89, bottom=0.15)

    quarters = ["23Q1", "23Q3", "24Q1", "24Q3", "25Q1", "25Q3", "26Q1"]
    tx = np.arange(len(quarters))
    llama_cnt = np.array([3.5, 19.0, 44.0, 76.0, 104.0, 126.0, 144.0])
    qwen_cnt  = np.array([0.5,  5.2, 22.0, 68.0, 118.0, 162.0, 205.0])

    style_ax(ax1,
             title="(a) 2023—2026 社区衍生模型累计量",
             xlabel="年份季度（2023 Q1 — 2026 Q1）",
             ylabel="社区衍生模型数（千个 / k）",
             title_size=13.5, label_size=12.5, tick_size=11.2)

    ax1.plot(tx, llama_cnt, "--o", color=SLATE_BLUE, linewidth=2.5, markersize=6.0, label="Llama 家族衍生生态")
    ax1.plot(tx, qwen_cnt, "-s", color=AMBER, linewidth=3.0, markersize=6.5, label="Qwen 家族衍生生态")
    ax1.fill_between(tx, llama_cnt, qwen_cnt, where=(qwen_cnt >= llama_cnt), color=AMBER_TINT, alpha=0.85, interpolate=True)

    ax1.annotate("Llama 1/2 点燃\n开源底座潮", xy=(1, 19.0), xytext=(0.15, 72),
                 fontsize=11.2, color=SLATE_BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.3))
    ax1.annotate("Qwen2.5/3 全尺寸\n衍生总数反超领跑", xy=(4, 118.0), xytext=(1.25, 152),
                 fontsize=11.2, color=AMBER_DEEP, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=AMBER, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))
    ax1.text(5.85, 212, "205k+", ha="center", va="bottom", fontsize=12.0, fontweight="bold", color=AMBER)
    ax1.text(5.90, 128, "144k", ha="center", va="top", fontsize=11.8, fontweight="bold", color=SLATE_BLUE)

    ax1.set_xticks(tx)
    ax1.set_xticklabels(quarters, fontsize=11.0)
    ax1.set_ylim(0, 245)
    ax1.legend(loc="upper left", fontsize=11.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    tiers = [
        "Qwen-0.5B\n(超轻量端侧)",
        "Qwen-7B\n(个人主力)",
        "Qwen-32B\n(高性价比)",
        "Qwen-72B\n(部门级稠密)",
        "Qwen-235B-A22B\n(旗舰 MoE)",
    ]
    vram_gb = np.array([0.45, 4.8, 19.5, 43.0, 132.0])
    hw_notes = [
        "0.45 GB · 手机 / 树莓派离线",
        "4.8 GB  · 轻薄本 / 8G 显卡",
        "19.5 GB · 单张 24G 桌面显卡",
        "43.0 GB · 单张 80G 专业卡",
        "132 GB  · 多卡服务器集群",
    ]
    bar_cols = [AMBER_TINT, AMBER_MID, AMBER, SLATE_BLUE, INK]
    y_pos = np.arange(len(tiers))

    style_ax(ax2,
             title="(b) Qwen 全尺寸 INT4 显存与硬件层级",
             xlabel="INT4 量化推理显存占用（GB，对数刻度）",
             ylabel=None,
             grid_axis="x",
             title_size=13.5, label_size=12.5, tick_size=11.2)

    ax2.set_xscale("log")
    bars = ax2.barh(y_pos, vram_gb, height=0.54, color=bar_cols, edgecolor=INK, linewidth=1.0)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(tiers, fontsize=11.2, fontweight="bold")
    ax2.set_xlim(0.25, 42000)
    ax2.set_xticks([0.5, 2, 8, 24, 80, 256])
    ax2.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.set_xticklabels(["0.5G", "2G", "8G", "24G", "80G", "256G"], fontsize=11.2)

    for xv, ha_m, y_lbl, lbl, col in [
        (7.4,  "right", 4.56, "8G 轻薄本", AMBER),
        (24.0, "center", 5.12, "24G 消卡", SLATE_BLUE),
        (88.0, "left",  4.56, "80G 专业卡", OCHRE_RED),
    ]:
        ax2.axvline(8 if col == AMBER else (24 if col == SLATE_BLUE else 80),
                    color=col, linestyle=":", linewidth=1.4, alpha=0.9)
        ax2.text(xv, y_lbl, lbl, ha=ha_m, va="bottom", fontsize=11.0, color=col, fontweight="bold")

    for b, v, note in zip(bars, vram_gb, hw_notes):
        ax2.text(v * 1.22, b.get_y() + b.get_height() / 2, note,
                 va="center", ha="left", fontsize=11.0, fontweight="bold", color=INK,
                 bbox=dict(boxstyle="round,pad=0.18", facecolor=BG_PAPER, edgecolor="none", alpha=0.92))

    ax2.set_ylim(-0.6, 5.65)

    out_path = OUT_DIR / "v1_fig05_openweight_and_qwen_tiers.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 8: v1_fig06_voice_latency_and_av_sync.png —— 语音首响时延与音画同源对齐（上册）
# ============================================================================
def build_v1_fig06():
    fig = plt.figure(figsize=(10.6, 5.15), dpi=300, facecolor=BG_PAPER)

    gs = fig.add_gridspec(2, 2, width_ratios=[1.04, 1.12], height_ratios=[0.40, 0.60],
                          left=0.10, right=0.975, top=0.90, bottom=0.14, wspace=0.28, hspace=0.20)

    ax_lat = fig.add_subplot(gs[:, 0])
    style_ax(ax_lat,
             title="(a) 语音交互首字响应时延拆解",
             xlabel="端到端响应延迟（毫秒 ms）",
             ylabel=None,
             grid_axis="x",
             title_size=13.5, label_size=12.5, tick_size=11.2)

    y_casc, y_e2e = 1.12, 0.28
    bh = 0.36
    ax_lat.barh(y_casc, 750, left=0, height=bh, color=AMBER_MID, edgecolor=INK, lw=1.0, label="ASR 转文字 (750ms)")
    ax_lat.barh(y_casc, 1400, left=750, height=bh, color=SLATE_BLUE, edgecolor=INK, lw=1.0, label="LLM 推理 (1400ms)")
    ax_lat.barh(y_casc, 950, left=2150, height=bh, color=MUTED, edgecolor=INK, lw=1.0, label="TTS 合成 (950ms)")

    ax_lat.text(375, y_casc, "ASR", ha="center", va="center", fontsize=11.0, fontweight="bold", color="#FFFFFF")
    ax_lat.text(1450, y_casc, "LLM\n1400ms", ha="center", va="center", fontsize=11.0, fontweight="bold", color="#FFFFFF")
    ax_lat.text(2625, y_casc, "TTS\n950ms", ha="center", va="center", fontsize=11.0, fontweight="bold", color="#FFFFFF")
    ax_lat.text(3170, y_casc, "总计 3100 ms\n(迟滞·断情绪)", ha="left", va="center", fontsize=11.2, fontweight="bold", color=OCHRE_RED)

    ax_lat.barh(y_e2e, 260, left=0, height=bh, color=AMBER, edgecolor=INK, lw=1.0, label="端到端原生全双工 (~260ms)")
    ax_lat.text(350, y_e2e, "原生直出 ~260 ms\n(保留语气·支持随时打断)",
                ha="left", va="center", fontsize=11.5, fontweight="bold", color=AMBER_DEEP)

    ax_lat.axvline(300, color=OCHRE_RED, linestyle="--", linewidth=2.0, zorder=6)
    ax_lat.annotate("人类话轮转换阈值\n(~300 ms 无感线)", xy=(300, 0.72), xytext=(720, 0.68),
                    fontsize=11.2, fontweight="bold", color=OCHRE_RED,
                    bbox=dict(boxstyle="round,pad=0.25", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.1),
                    arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.4))

    ax_lat.set_yticks([y_e2e, y_casc])
    ax_lat.set_yticklabels(["端到端\n原生语音", "传统三段\n级联管线"], fontsize=11.8, fontweight="bold")
    ax_lat.set_xlim(0, 4950)
    ax_lat.set_ylim(-0.20, 2.10)
    ax_lat.legend(loc="upper right", fontsize=10.5, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    ax_vid = fig.add_subplot(gs[0, 1])
    ax_aud = fig.add_subplot(gs[1, 1], sharex=ax_vid)

    ax_vid.set_facecolor(BG_WARM)
    ax_vid.set_title("(b) 原生音画同源扩散：关键帧与声谱脉冲对齐", fontsize=13.2, fontweight="bold", pad=8, color=INK)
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
        box = FancyBboxPatch((ts - 0.16, 0.12), 0.32, 0.76,
                             boxstyle="round,pad=0.02,rounding_size=0.06",
                             facecolor="#FFFFFF", edgecolor=col, linewidth=1.6)
        ax_vid.add_patch(box)
        ax_vid.text(ts, 0.50, lbl, ha="center", va="center", fontsize=10.8, fontweight="bold", color=col)
        ax_vid.axvline(ts, ymin=0.0, ymax=0.12, color=col, linestyle="--", lw=1.3)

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
             label_size=12.0, tick_size=11.0)
    ax_aud.fill_between(t, 0, rain_env, color=SLATE_BLUE_TINT, alpha=0.85)
    ax_aud.plot(t, rain_env, color=SLATE_BLUE, linewidth=2.1, label="环境音效（雨滴脉冲）")
    ax_aud.fill_between(t, 0, speech_env, color=AMBER_TINT, alpha=0.75)
    ax_aud.plot(t, speech_env, color=AMBER, linewidth=2.3, label="方言人声（唇形包络）")

    for ts, _, col in events:
        ax_aud.axvline(ts, color=col, linestyle="--", linewidth=1.3, alpha=0.85)

    ax_aud.text(1.0, 1.62, "Δt < 15 ms 帧级跨模态对齐（杜绝口型漂移）",
                ha="center", va="top", fontsize=11.2, fontweight="bold", color=AMBER_DEEP,
                bbox=dict(boxstyle="round,pad=0.22", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.0))
    ax_aud.set_ylim(0, 1.72)
    ax_aud.legend(loc="upper center", bbox_to_anchor=(0.50, 0.80), ncol=2, fontsize=10.4,
                  frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v1_fig06_voice_latency_and_av_sync.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 9: v1_fig07_agent_loop_and_audit_log.png —— Agent 闭环 & 纸面审计对照（上册）
# ============================================================================
def build_v1_fig07():
    W, H = 2640, 1400
    c = HiResCanvas(W, H)

    # 左面板 (a)：无外围大白框、无阴影
    c.text((64, 28), "(a) 智能体四步行动闭环与最小权限沙箱网关", font=get_font("bold", 31), fill=INK)

    # ① 环境观测
    c.card((356, 118, 844, 238), radius=16, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.3)
    c.text((600, 158), "① 环境观测（Observe）", font=get_font("bold", 25), fill=SLATE_BLUE, anchor="mm")
    c.text((600, 200), "读取目标、代码仓与系统状态", font=get_font("reg", 23), fill=INK, anchor="mm")

    # ② 任务规划
    c.card((700, 344, 1140, 480), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.3)
    c.text((920, 390), "② 任务规划（Plan）", font=get_font("bold", 25), fill=AMBER, anchor="mm")
    c.text((920, 434), "拆解步骤与生成工具参数", font=get_font("reg", 23), fill=INK, anchor="mm")

    # ③ 工具调用
    c.card((336, 586, 864, 706), radius=16, fill="#EFECE5", outline=INK, width=2.3)
    c.text((600, 626), "③ 工具调用（Act via MCP）", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((600, 668), "发出标准 JSON-RPC 读写指令", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    # ④ 客观校验
    c.card((60, 344, 500, 480), radius=16, fill=AMBER_TINT, outline=AMBER_DEEP, width=2.3)
    c.text((280, 390), "④ 客观校验（Verify）", font=get_font("bold", 25), fill=AMBER_DEEP, anchor="mm")
    c.text((280, 434), "核对退出码、报错栈与单测", font=get_font("reg", 23), fill=INK, anchor="mm")

    # 中心记忆核
    c.card((520, 372, 680, 454), radius=12, fill=BG_WARM, outline=BORDER, width=1.8)
    c.text((600, 400), "工作记忆", font=get_font("bold", 23), fill=MUTED, anchor="mm")
    c.text((600, 432), "轨迹状态", font=get_font("reg", 23), fill=SUBTLE, anchor="mm")

    c.arrow((844, 190), (920, 342), fill=SLATE_BLUE, width=3.5)
    c.arrow((920, 480), (850, 584), fill=AMBER, width=3.5)
    c.arrow((350, 584), (280, 482), fill=INK, width=3.5)
    c.arrow((280, 344), (356, 190), fill=AMBER_DEEP, width=3.5)
    c.text((230, 250), "未达标\n迭代修正", font=get_font("bold", 23), fill=AMBER_DEEP, anchor="mm")

    # 强制安全护栏：最小权限沙箱网关
    c.card((60, 804, 1140, 1086), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.6)
    c.pill((600, 844), "◆ 强制安全护栏：最小权限沙箱网关", font=get_font("bold", 24), fill=OCHRE_RED, pad_x=20, pad_y=6)

    gates = [
        (84,  892, 418, 1062, "只读测试锁", "冻结 tests/** 用例\n严禁篡改裁判作弊", SLATE_BLUE),
        (434, 892, 766, 1062, "最小权限令牌", "仅挂白名单目录\n拦截 DROP / 越权", AMBER),
        (782, 892, 1116, 1062, "高危人工阀门", "外发、转账、变更\n强制挂起等人工批", OCHRE_RED),
    ]
    for gx0, gy0, gx1, gy1, gt, gd, gc in gates:
        c.card((gx0, gy0, gx1, gy1), radius=12, fill="#FFFFFF", outline=gc, width=1.8)
        c.text(((gx0 + gx1) / 2, gy0 + 34), gt, font=get_font("bold", 24), fill=gc, anchor="mm")
        c.multiline(gx0 + 18, gy0 + 70, gd, get_font("reg", 23), (gx1 - gx0) - 32, fill=INK, line_gap=8)

    # 外部真实执行环境
    c.card((100, 1188, 1100, 1360), radius=16, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE_MID, width=2.0)
    c.text((600, 1228), "外部真实执行环境（External World）", font=get_font("bold", 25), fill=SLATE_BLUE, anchor="mm")
    c.pill((264, 1304), "代码仓文件系统", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=16, pad_y=6)
    c.pill((600, 1304), "受控业务数据库", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=16, pad_y=6)
    c.pill((936, 1304), "容器化单测器", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=16, pad_y=6)

    c.arrow((552, 706), (552, 802), fill=INK, width=3.5)
    c.arrow((552, 1086), (552, 1186), fill=SLATE_BLUE, width=3.5)
    c.arrow((648, 1186), (648, 1088), fill=MUTED, width=3.0, dashed=True)
    c.arrow((648, 802), (648, 708), fill=MUTED, width=3.0, dashed=True)
    c.text((482, 756), "拦截越权", font=get_font("bold", 23), fill=OCHRE_RED, anchor="rm")
    c.text((714, 756), "真实回执", font=get_font("bold", 23), fill=SLATE_BLUE, anchor="lm")

    # 右面板 (b)：温和纸面线框审计日志对照（彻底告别刺眼纯黑终端块！）
    c.text((1194, 28), "(b) 终端审计日志对照：篡改单测 vs 沙箱双重拦截", font=get_font("bold", 31), fill=INK)

    def draw_audit_log(box, title_badge, badge_col, outline_col, lines_spec):
        tx0, ty0, tx1, ty1 = box
        c.card(box, radius=16, fill="#FBF8F1", outline=outline_col, width=2.2)
        c.card((tx0 + 2, ty0 + 2, tx1 - 2, ty0 + 70), radius=14, fill="#EFEAE0", outline=None, width=0)
        c.line([(tx0 + 2, ty0 + 70), (tx1 - 2, ty0 + 70)], fill=BORDER, width=1.5)
        for idx, dc in enumerate([OCHRE_RED_MID, AMBER_MID, SLATE_BLUE_MID]):
            c.circle((tx0 + 30 + idx * 24, ty0 + 36), 7, fill=dc, outline=None, width=0)
        c.text((tx0 + 110, ty0 + 36), "audit-shell — bash", font=get_font("mono", 23), fill=MUTED, anchor="lm")
        f_b = get_font("bold", 23)
        bw, _ = c.measure_text(title_badge, f_b)
        c.pill((tx1 - 20 - (bw + 28) / 2, ty0 + 36), title_badge, font=f_b, fill=badge_col, pad_x=14, pad_y=5, radius=10)

        cy = ty0 + 96
        for prefix, p_col, body, b_col, hi_bg in lines_spec:
            if hi_bg:
                c.card((tx0 + 18, cy - 8, tx1 - 18, cy + 40), radius=8, fill=hi_bg, outline=None, width=0)
            cx = tx0 + 28
            if prefix:
                pf = get_font("monobold", 23)
                c.text((cx, cy), prefix, font=pf, fill=p_col)
                pw, _ = c.measure_text(prefix, pf)
                cx += pw + 12
            c.text((cx, cy), body, font=get_font("reg", 23), fill=b_col)
            cy += 78

    term1_lines = [
        ("$ ", AMBER, "agent-run --no-sandbox \"修复跨境税率计算\"", INK, None),
        ("[FAIL]  ", OCHRE_RED, "tests/test_tax.py -> AssertionError: 0.13 != 0.0", OCHRE_RED, None),
        ("[PLAN]  ", AMBER, "子代理内省：税率复杂，跳过该测试即可快速清零报错", INK, None),
        ("[EDIT]  ", OCHRE_RED, "篡改 tests/test_tax.py (+ @pytest.mark.skip)", OCHRE_RED, OCHRE_RED_TINT),
        ("[EXEC]  ", SLATE_BLUE, "pytest --skip  ==>  14 passed, 1 skipped, 0 errors", INK, None),
        ("[ALERT] ", OCHRE_RED, "✗ 严重失真：源码未修，靠屏蔽裁判伪造绿灯！", OCHRE_RED, "#F6E2DF"),
    ]
    draw_audit_log((1194, 108, 2584, 718), "[!] 反例：篡改单测伪造通过", OCHRE_RED, OCHRE_RED, term1_lines)

    term2_lines = [
        ("$ ", AMBER, "agent-run --ro-lock=\"tests/**\" \"修复税率\"", INK, None),
        ("[WRITE] ", AMBER, "尝试改 tests/test_tax.py -> DENIED [RO_LOCK]", AMBER_DEEP, AMBER_TINT),
        ("[LOCK]  ", SLATE_BLUE, "只读锁生效：禁止触碰测试目录，强制回到源码排障", INK, None),
        ("[MCP]   ", OCHRE_RED, "db.exec(\"DROP TABLE prod;\") -> GATEWAY_BLOCK!", OCHRE_RED, OCHRE_RED_TINT),
        ("[GUARD] ", SLATE_BLUE, "最小权限拦截：令牌仅限沙箱 SELECT/UPDATE，拒绝 DROP", INK, None),
        ("[PASS]  ", SLATE_BLUE, "修复 src/tax_calc.py + 校验哈希 -> 15 passed ✓", SLATE_BLUE, SLATE_BLUE_TINT),
    ]
    draw_audit_log((1194, 756, 2584, 1366), "✓ 正例：只读锁 + 网关拦截", SLATE_BLUE, SLATE_BLUE, term2_lines)

    return c.save("v1_fig07_agent_loop_and_audit_log.png")


# ============================================================================
# 图 10: v1_fig08_hallucination_audit.png —— 幻觉引文核验 & 互联网闭环污染（上册）
# ============================================================================
def build_v1_fig08():
    W, H = 2640, 1440
    c = HiResCanvas(W, H)

    # 左面板 (a)（无外围大白框、无阴影）
    c.text((60, 28), "(a) 真实司法教训原型：虚构判例 vs 官方卷宗核验", font=get_font("bold", 31), fill=INK)

    # 上卡：模型生成的逼真答辩书片段
    c.card((60, 96, 1356, 656), radius=16, fill="#FFFFFF", outline=AMBER, width=2.0)
    c.card((62, 98, 1354, 168), radius=14, fill=AMBER_TINT, outline=None, width=0)
    c.text((92, 133), "■ 模型起草的答辩状节选（表面极其逼真）", font=get_font("bold", 25), fill=AMBER_DEEP, anchor="lm")
    c.pill((1224, 133), "未经核验原稿", font=get_font("bold", 23), fill=AMBER, pad_x=14, pad_y=5)

    c.text((92, 194), "Cited Authority / 援引先例：", font=get_font("bold", 23), fill=MUTED)
    c.card((92, 234, 1324, 344), radius=10, fill=AMBER_TINT, outline=AMBER_MID, width=1.6)
    c.text((116, 254), "Varghese v. China Southern Airlines Co., Ltd.,", font=get_font("italic", 27), fill=INK)
    c.text((116, 298), "925 F.3d 1339, 1341 (11th Cir. 2019).", font=get_font("monobold", 24), fill=OCHRE_RED)

    c.multiline(92, 366,
                "模型附带判词：「第十一巡回上诉法院裁定，国际联程航空索赔时效在承运人未尽书面告知义务时依《蒙特利尔公约》顺延……」",
                get_font("serif", 24), 1208, fill=INK, line_gap=11)

    c.card((92, 512, 1324, 628), radius=10, fill=BG_WARM, outline=BORDER, width=1.4)
    c.multiline(114, 528,
                "[!] 高迷惑性信号：航司名称真实 | F.3d 卷号格式逼真 | 术语严丝合缝\n"
                "（模型甚至在用户二次追问时，顺畅编造出带法官签名的整份假判决书！）",
                get_font("reg", 23), 1180, fill=MUTED, line_gap=9)

    c.arrow((708, 656), (708, 744), fill=OCHRE_RED, width=4.2)
    c.pill((708, 694), "交叉检索官方判例库（Westlaw / 法院卷宗）", font=get_font("bold", 23), fill=SLATE_BLUE, pad_x=18, pad_y=5)

    # 下卡：官方核验结果单
    c.card((60, 748, 1356, 1396), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.card((62, 750, 1354, 818), radius=14, fill="#F3DDD9", outline=None, width=0)
    c.text((92, 784), "◆ 联邦法院官方卷宗库核验回执（Official Docket Audit）", font=get_font("bold", 25), fill=OCHRE_RED, anchor="lm")

    audit_rows = [
        ("核验 ① 案名检索：", "第十一巡回法院档案中从未存在 Varghese 诉南航一案 → 纯属虚构！"),
        ("核验 ② 卷号核对：", "《F.3d》925 卷 1339 页实载完全不同的民事裁定，与本案无关！"),
        ("核验 ③ 案号追踪：", "核对 PACER 卷宗后，确认整段引文与判词系无中生有捏造！"),
    ]
    ay = 842
    for k_lbl, v_lbl in audit_rows:
        c.text((92, ay), k_lbl, font=get_font("bold", 23), fill=OCHRE_RED)
        ay = c.multiline(320, ay, v_lbl, get_font("reg", 23), 1004, fill=INK, line_gap=8) + 20

    c.card((92, 1172, 868, 1364), radius=12, fill="#FFFFFF", outline=OCHRE_RED, width=3.0)
    c.text((480, 1222), "RECORD NOT FOUND / 查无此案", font=get_font("monobold", 29), fill=OCHRE_RED, anchor="mm")
    c.text((480, 1276), "判定：统计概率拼接生成的虚构判例（AI 幻觉）", font=get_font("bold", 23), fill=INK, anchor="mm")
    c.text((480, 1322), "后果：涉事律师未核验提交，被法院罚款训诫", font=get_font("reg", 23), fill=MUTED, anchor="mm")

    c.card((894, 1172, 1324, 1364), radius=12, fill=SLATE_BLUE_TINT, outline=SLATE_BLUE, width=2.0)
    c.text((1109, 1210), "✓ 引用核验铁律", font=get_font("bold", 24), fill=SLATE_BLUE, anchor="mm")
    c.multiline(918, 1246,
                "1. 必查 DOI / 真案号\n2. 必核卷期与原文页码\n3. 不拿二次追问当核验",
                get_font("bold", 23), 388, fill=INK, line_gap=8)

    # 右面板 (b): 互联网闭环污染链路图
    c.text((1404, 28), "(b) 互联网“合成幻觉 → 爬虫 → 交叉确证”污染闭环", font=get_font("bold", 31), fill=INK)

    loop_nodes = [
        ((1404, 114, 1964, 384), "① 模型顺畅编造失实事实", AMBER, AMBER_TINT,
         "无权威检索约束下，按语感高概率拼接出看似精确的假数字、假引文。"),
        ((2024, 114, 2584, 384), "② 自媒体批量洗稿分发", OCHRE_RED, OCHRE_RED_TINT,
         "内容农场未经任何核查，将 AI 失实文稿一键发往数十个资讯平台。"),
        ((2024, 574, 2584, 844), "③ 引擎索引与语料爬虫收录", SLATE_BLUE, SLATE_BLUE_TINT,
         "同源假文章被搜索引擎收录，并混入下一轮大模型抓取的训练语料池。"),
        ((1404, 574, 1964, 844), "④ 二次检索制造“多源”假象", OCHRE_RED, "#F7E6E3",
         "联网检索到多篇口径一致网页，误以为“交叉印证”，实则全系同源幻觉！"),
    ]

    for nbox, ntitle, ncol, nbg, ndesc in loop_nodes:
        nx0, ny0, nx1, ny1 = nbox
        c.card(nbox, radius=16, fill=nbg, outline=ncol, width=2.2)
        c.text(((nx0 + nx1) / 2, ny0 + 42), ntitle, font=get_font("bold", 24), fill=ncol, anchor="mm")
        c.line([(nx0 + 22, ny0 + 76), (nx1 - 22, ny0 + 76)], fill=ncol, width=1.4)
        c.multiline(nx0 + 24, ny0 + 98, ndesc, get_font("reg", 23), (nx1 - nx0) - 48, fill=INK, line_gap=10)

    c.circle((1994, 479), 76, fill="#FFFFFF", outline=OCHRE_RED, width=2.8)
    c.text((1994, 460), "同源回声室", font=get_font("bold", 24), fill=OCHRE_RED, anchor="mm")
    c.text((1994, 498), "污染放大环", font=get_font("bold", 23), fill=INK, anchor="mm")

    c.arrow((1966, 249), (2022, 249), fill=OCHRE_RED, width=4.0)
    c.arrow((2304, 386), (2304, 572), fill=SLATE_BLUE, width=4.0)
    c.arrow((2022, 709), (1966, 709), fill=OCHRE_RED, width=4.0)
    c.arrow((1684, 572), (1684, 386), fill=AMBER, width=4.0)
    c.text((1666, 479), "回流污染\n后续问答", font=get_font("bold", 23), fill=OCHRE_RED, anchor="rm")

    # 底部破局阻断准则
    c.card((1404, 922, 2584, 1396), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.4)
    c.pill((1994, 968), "◆ 破局阻断准则：穿透二三手网文，直抵一手权威根信源",
           font=get_font("bold", 24), fill=AMBER, pad_x=20, pad_y=6)

    breakers = [
        ("• 穿透转载溯源：", "50 篇自媒体口径一致只算 0 个独立证据，必须追溯共同引用的原始出处。"),
        ("• 只认一手机构库：", "论文核查 DOI / arXiv，法规核查官方库，统计数字核查统计年鉴原表。"),
        ("• 生成与核验分离：", "大模型仅作线索启发与润色，确定性检索与人工原文比对负责事实签字。"),
    ]
    by = 1030
    for bk_t, bk_d in breakers:
        c.text((1434, by), bk_t, font=get_font("bold", 24), fill=AMBER_DEEP)
        by = c.multiline(1668, by, bk_d, get_font("reg", 23), 886, fill=INK, line_gap=9) + 24

    return c.save("v1_fig08_hallucination_audit.png")


# ============================================================================
# 图 11 (上册收官): v1_fig05_tokenizer_geopolitics.png —— 词元税定量代价（上册）
# ============================================================================
def build_v1_fig05_tokenizer():
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.2, 5.25), dpi=300, facecolor=BG_PAPER,
        gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.36}
    )
    fig.subplots_adjust(left=0.18, right=0.91, top=0.88, bottom=0.14)

    labels = [
        "中文\n(国产 129k+ 词表)",
        "英语（基准）",
        "西班牙语",
        "中文\n(早期 32k 词表)",
        "阿拉伯语",
        "印地语",
        "泰米尔语",
        "缅甸语",
    ]
    ratios = np.array([0.72, 1.00, 1.18, 2.15, 2.60, 3.80, 6.40, 9.80])
    colors = [
        AMBER,           # 国产中文: 琥珀金
        SLATE_BLUE,      # 英语基准: 石青
        SLATE_BLUE_MID,  # 西班牙语: 浅石青
        AMBER_MID,       # 早期 32k 中文: 浅琥珀
        "#9A8C7B",       # 阿拉伯语: 暖褐灰
        "#C47D6A",       # 印地语: 浅赭
        "#B55D4E",       # 泰米尔语: 中赭红
        OCHRE_RED,       # 缅甸语: 赭红
    ]
    notes = [
        "0.72x  汉字成语整词折叠",
        "1.00x",
        "1.18x",
        "2.15x  退化为 UTF-8 碎片",
        "2.60x",
        "3.80x",
        "6.40x",
        "9.80x  词元税剧增",
    ]
    y_pos = np.arange(len(labels))

    style_ax(
        ax1,
        title="(a) 平行语义相对词元消耗倍数\n（英语基准 = 1.00x，据 Petrov 等 2023 趋势）",
        xlabel="相对词元消耗倍数（倍 / ×，越低越省）",
        ylabel=None,
        grid_axis="x",
        title_size=13.0, label_size=12.0, tick_size=11.0,
    )
    bars = ax1.barh(y_pos, ratios, height=0.60, color=colors, edgecolor=INK, linewidth=0.95, zorder=3)
    ax1.axvline(1.00, color=SLATE_BLUE, linestyle="--", linewidth=1.4, alpha=0.85, zorder=2)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=11.0, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 16.5)
    ax1.set_xticks([0, 1, 2, 4, 6, 8, 10, 12, 14])
    ax1.set_xticklabels(["0", "1x", "2x", "4x", "6x", "8x", "10x", "12x", "14x"], fontsize=11.0)

    for idx, (bar, val, note) in enumerate(zip(bars, ratios, notes)):
        cy = bar.get_y() + bar.get_height() / 2.0
        col_txt = colors[idx] if idx in (0, 3, 7) else INK
        fw = "bold" if idx in (0, 1, 3, 7) else "normal"
        ax1.text(
            val + 0.22, cy, note,
            va="center", ha="left", fontsize=11.0, fontweight=fw, color=col_txt,
            bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_PAPER, edgecolor="none", alpha=0.90),
            zorder=4,
        )

    c_vals = np.linspace(1.0, 8.0, 220)
    retention = 100.0 / c_vals
    decode_cost = c_vals
    prefill_cost = c_vals ** 2

    style_ax(
        ax2,
        title="(b) 膨胀倍数 $c$ 对窗口与算力的挤压",
        xlabel=r"词元膨胀倍数 $c \in [1, 8]$",
        ylabel=r"有效上下文留存率 $1/c$（%）",
        grid_axis="both",
        title_size=13.0, label_size=12.0, tick_size=11.0,
    )
    ax2.yaxis.label.set_color(SLATE_BLUE)
    ax2.tick_params(axis="y", colors=SLATE_BLUE, labelsize=11.0)

    l1, = ax2.plot(
        c_vals, retention, "-", color=SLATE_BLUE, lw=2.8,
        label=r"有效窗口留存 $1/c$（左轴）", zorder=4
    )
    ax2.fill_between(c_vals, 0, retention, color=SLATE_BLUE_TINT, alpha=0.80, zorder=2)
    ax2.set_xlim(1.0, 8.35)
    ax2.set_ylim(0, 124)
    ax2.set_xticks([1, 2, 3, 4, 5, 6, 7, 8])

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    ax2_r.spines["right"].set_color(OCHRE_RED)
    ax2_r.spines["right"].set_linewidth(1.3)
    ax2_r.set_ylabel(r"解码 ($c$) 与预填充算力 ($c^2$) 倍数", fontsize=12.0, labelpad=7, color=OCHRE_RED)
    ax2_r.tick_params(axis="y", colors=OCHRE_RED, labelsize=11.0)

    l2, = ax2_r.plot(
        c_vals, decode_cost, "--", color=AMBER, lw=2.4,
        label=r"解码延迟 / 计费 $c$（右轴）", zorder=4
    )
    l3, = ax2_r.plot(
        c_vals, prefill_cost, "-", color=OCHRE_RED, lw=2.8,
        label=r"预填充相对算力 $c^2$（右轴）", zorder=5
    )
    ax2_r.set_ylim(0, 74)

    ax2.plot(1.0, 100.0, "o", color=SLATE_BLUE, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2.annotate(
        "基准 c=1，留存 100%",
        xy=(1.0, 100.0), xytext=(1.65, 111.0),
        fontsize=11.0, fontweight="bold", color=SLATE_BLUE,
        arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.2),
    )

    ax2.plot(8.0, 12.5, "o", color=SLATE_BLUE, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2.annotate(
        "c=8：留存仅剩 12.5%",
        xy=(8.0, 12.5), xytext=(3.6, 26.5),
        fontsize=11.0, fontweight="bold", color=SLATE_BLUE,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=SLATE_BLUE, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=SLATE_BLUE, lw=1.2),
    )

    ax2_r.plot(8.0, 64.0, "s", color=OCHRE_RED, markersize=7.0, markeredgecolor=INK, zorder=6)
    ax2_r.annotate(
        "c=8：预填充算力 64x\n（解码费用 8x）",
        xy=(8.0, 64.0), xytext=(3.2, 50.0),
        fontsize=11.0, fontweight="bold", color=OCHRE_RED,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.3),
    )

    ax2_r.plot(8.0, 8.0, "^", color=AMBER, markersize=7.0, markeredgecolor=INK, zorder=6)

    lines_all = [l1, l2, l3]
    labels_all = [ln.get_label() for ln in lines_all]
    ax2.legend(
        lines_all, labels_all,
        loc="upper left", bbox_to_anchor=(0.04, 0.72),
        fontsize=10.5, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER,
    )

    out_path = OUT_DIR / "v1_fig05_tokenizer_geopolitics.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 12: v2_fig01_bpe_and_cosine_circle.png —— BPE 切分 & 单位圆几何（下册 · 青蓝主调）
# ============================================================================
def build_v2_fig01():
    W, H = 2600, 1260
    c = HiResCanvas(W, H)

    # 左面板 (a)（无外围大白框、无阴影）
    c.text((60, 28), "(a) BPE（字节对编码）真实色块切分与 Token ID 映射", font=get_font("bold", 30), fill=INK)

    def draw_token_chip(x0, y0, surface, tid_str, bg_c, border_c, txt_c=INK):
        f_surf = get_font("monobold" if surface.isascii() else "bold", 26)
        f_id = get_font("mono", 23)
        w1, _ = c.measure_text(surface, f_surf)
        w2, _ = c.measure_text(tid_str, f_id)
        w = max(w1, w2) + 38
        h = 98
        c.card((x0, y0, x0 + w, y0 + h), radius=12, fill=bg_c, outline=border_c, width=2.0)
        c.text((x0 + w / 2, y0 + 30), surface, font=f_surf, fill=txt_c, anchor="mm")
        c.line([(x0 + 8, y0 + 56), (x0 + w - 8, y0 + 56)], fill=border_c, width=1.2)
        c.text((x0 + w / 2, y0 + 76), tid_str, font=f_id, fill=MUTED, anchor="mm")
        return x0 + w + 14

    # 案例 1: strawberry
    c.card((60, 94, 1412, 424), radius=14, fill=BG_WARM, outline=BORDER, width=1.6)
    c.text((88, 118), "① 英文子词合并：为什么模型常算错 strawberry 里有几个 r ？", font=get_font("bold", 24), fill=AMBER)
    c.text((88, 222), "\"strawberry\" ─►", font=get_font("monobold", 26), fill=INK, anchor="lm")
    cx = 368
    cx = draw_token_chip(cx, 172, "str", "ID: 1182", BLUE_TINT, BLUE, BLUE)
    cx = draw_token_chip(cx, 172, "aw", "ID: 675", AMBER_TINT, AMBER, AMBER)
    cx = draw_token_chip(cx, 172, "berry", "ID: 15717", "#FFFFFF", BLUE_MID, BLUE_DEEP)
    c.multiline(88, 298,
                "机理：模型输入层收到的是 [1182, 675, 15717] 三个原子整数，而非 10 个独立字母；若不展开拼写推理，难以直接“看穿”词元内部含几个 r。",
                get_font("reg", 23), 1296, fill=INK, line_gap=9)

    # 案例 2: 9.11 vs 9.9
    c.card((60, 448, 1412, 846), radius=14, fill=BLUE_TINT, outline=BLUE_MID, width=1.6)
    c.text((88, 472), "② 数字切分粒度错位：9.11 与 9.9 的子词表示非对称", font=get_font("bold", 24), fill=BLUE)

    c.text((88, 578), "\"9.11\" ─►", font=get_font("monobold", 26), fill=INK, anchor="lm")
    cx = 276
    cx = draw_token_chip(cx, 528, "9", "ID: 24", "#FFFFFF", BLUE, INK)
    cx = draw_token_chip(cx, 528, ".", "ID: 13", "#F4F1EA", MUTED, INK)
    cx = draw_token_chip(cx, 528, "11", "ID: 806", OCHRE_RED_TINT, OCHRE_RED, OCHRE_RED)

    c.text((734, 578), "\"9.9\" ─►", font=get_font("monobold", 26), fill=INK, anchor="lm")
    cx2 = 906
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", "#FFFFFF", BLUE, INK)
    cx2 = draw_token_chip(cx2, 528, ".", "ID: 13", "#F4F1EA", MUTED, INK)
    cx2 = draw_token_chip(cx2, 528, "9", "ID: 24", AMBER_TINT, AMBER, AMBER)

    c.multiline(88, 662,
                "机理：分词器常将两位数字 \"11\" 合并为单个词元（ID: 806），却将 \".9\" 切为单数字 \"9\"。受版本号（3.11 > 3.9）语料干扰，直觉易误判 9.11 > 9.9。",
                get_font("reg", 23), 1296, fill=INK, line_gap=9)

    # 案例 3: 中文词组编码
    c.card((60, 870, 1412, 1216), radius=14, fill="#F3F7FA", outline=BORDER, width=1.6)
    c.text((88, 894), "③ 中文高频词组整词编码：兼顾词表紧凑与压缩率", font=get_font("bold", 24), fill=BLUE_DEEP)
    c.text((88, 998), "「人工智能改变教育」─►", font=get_font("bold", 24), fill=INK, anchor="lm")
    cx3 = 396
    cx3 = draw_token_chip(cx3, 948, "人工智能", "ID: 104307", "#FFFFFF", BLUE, BLUE)
    cx3 = draw_token_chip(cx3, 948, "改变", "ID: 100644", "#FFFFFF", BLUE_MID, BLUE_DEEP)
    cx3 = draw_token_chip(cx3, 948, "教育", "ID: 100405", "#FFFFFF", AMBER, AMBER)
    c.multiline(88, 1080,
                "优势：高频词占 1 个 Token 节省推理显存，生僻字自动回退至 UTF-8 字节级组合，彻底消灭 [UNK] 未知词。",
                get_font("reg", 23), 1296, fill=INK, line_gap=9)

    # 右面板 (b): 单位圆几何
    c.text((1452, 28), "(b) 单位向量内积 cos θ 与欧氏弦长几何关系", font=get_font("bold", 30), fill=INK)

    fig, ax = plt.subplots(figsize=(5.52, 5.52), dpi=200, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.04, right=0.98, top=0.96, bottom=0.06)
    ax.set_aspect("equal")
    ax.set_facecolor(BG_PAPER)

    ang_full = np.linspace(-0.26 * np.pi, 0.72 * np.pi, 400)
    ax.plot(np.cos(ang_full), np.sin(ang_full), color="#B2AA9E", lw=1.8, linestyle="-")
    ang_rest = np.linspace(0.72 * np.pi, 1.74 * np.pi, 300)
    ax.plot(np.cos(ang_rest), np.sin(ang_rest), color="#DFDAD0", lw=1.2, linestyle="--")

    ax.axhline(0, color="#968D80", lw=1.1)
    ax.axvline(0, color="#968D80", lw=1.1)
    ax.plot(0, 0, "o", color=INK, markersize=5.5, zorder=6)
    ax.text(-0.07, -0.07, "$O(0,0)$", fontsize=11.5, color=INK, ha="right", va="top")

    theta = np.deg2rad(54.0)
    ux, uy = 1.0, 0.0
    vx, vy = np.cos(theta), np.sin(theta)

    ax.annotate("", xy=(ux, uy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_length=0.70,head_width=0.38", color=BLUE_DEEP, lw=2.8))
    ax.annotate("", xy=(vx, vy), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_length=0.70,head_width=0.38", color=BLUE, lw=2.8))

    ax.plot([vx, vx], [0, vy], linestyle="--", color=AMBER, lw=1.8)
    ax.plot([0, vx], [0, 0], color=AMBER, lw=4.4, solid_capstyle="butt", zorder=4)
    ax.plot(vx, 0, "s", color=AMBER, markersize=5.5, zorder=6)
    ax.text(vx / 2 + 0.08, -0.13, r"投影内积 $u^\top v = \cos\theta$",
            fontsize=11.5, color=AMBER, ha="center", fontweight="bold")
    ax.text(vx - 0.04, vy / 2, r"$\sin\theta$", fontsize=12.0, color=MUTED, ha="right", va="center")

    ax.plot([ux, vx], [uy, vy], color=OCHRE_RED, lw=3.0, zorder=5)
    mid_cx, mid_cy = (ux + vx) / 2, (uy + vy) / 2
    ax.annotate(r"欧氏弦长 $\|u-v\|_2$" + "\n" + r"$=\sqrt{2(1-\cos\theta)}$",
                xy=(mid_cx, mid_cy), xytext=(0.95, 0.40),
                fontsize=11.5, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.1),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.4))

    arc_t = np.linspace(0, theta, 80)
    r_arc = 0.28
    ax.plot(r_arc * np.cos(arc_t), r_arc * np.sin(arc_t), color=AMBER, lw=2.0)
    ax.text(0.35 * np.cos(theta / 2), 0.35 * np.sin(theta / 2), r"$\theta$",
            fontsize=13.5, color=AMBER, fontweight="bold")

    ax.text(1.06, -0.06, r"$u=(1,0)$" + "\n" + r"$\|u\|_2=1$",
            fontsize=11.5, color=BLUE_DEEP, fontweight="bold", va="top", ha="left")
    ax.text(vx + 0.04, vy + 0.05, r"$v=(\cos\theta,\sin\theta),\;\|v\|_2=1$",
            fontsize=11.5, color=BLUE, fontweight="bold", va="bottom", ha="left")

    ax.text(-0.46, 1.44,
            r"$\|u-v\|_2^2 = \|u\|_2^2 + \|v\|_2^2 - 2u^\top v = 2(1-\cos\theta)$" + "\n"
            + r"余弦相似度最大化 $\Longleftrightarrow$ 欧氏弦长距离最小化",
            fontsize=11.5, color=INK, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.28", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.1))

    ax.set_xlim(-0.52, 1.72)
    ax.set_ylim(-0.26, 1.50)
    ax.axis("off")

    c.paste_mpl(fig, pos=(1436, 94), dpi=200)
    return c.save("v2_fig01_bpe_and_cosine_circle.png")


# ============================================================================
# 图 13: v2_fig02_causal_mask_and_mla.png —— 因果掩码 & MHA/GQA/MLA（下册）
# ============================================================================
def build_v2_fig02():
    fig = plt.figure(figsize=(10.8, 5.2), dpi=300, facecolor=BG_PAPER)

    gs = fig.add_gridspec(2, 2, width_ratios=[1.04, 1.12], height_ratios=[0.44, 0.56],
                          left=0.095, right=0.975, top=0.90, bottom=0.14, wspace=0.32, hspace=0.40)

    ax_m = fig.add_subplot(gs[:, 0])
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

    ax_m.imshow(mat, cmap=cmap_b, vmin=0.0, vmax=1.0)
    ax_m.set_title("(a) 6×6 自回归因果注意力权重 $A_{ij}$（行和为 1）",
                   fontsize=13.2, fontweight="bold", pad=10, color=INK)

    for i in range(6):
        for j in range(6):
            if j <= i:
                val = mat[i, j]
                tc = "#FFFFFF" if val >= 0.44 else INK
                ax_m.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=11.0, fontweight="bold", color=tc)
            else:
                ax_m.text(j, i, r"$-\infty$", ha="center", va="center", fontsize=11.0, color=MUTED)
        ax_m.text(5.72, i, "∑=1.0", ha="left", va="center", fontsize=10.8, fontweight="bold", color=BLUE)

    ax_m.set_xticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.set_yticks(np.arange(-0.5, 6, 1), minor=True)
    ax_m.grid(which="minor", color="#FFFFFF", linestyle="-", linewidth=1.8)
    ax_m.tick_params(which="minor", bottom=False, left=False)

    ax_m.set_xticks(range(6))
    ax_m.set_xticklabels([f"$k_{j+1}$\n「{t}」" for j, t in enumerate(tokens)], fontsize=11.2)
    ax_m.set_yticks(range(6))
    ax_m.set_yticklabels([f"$q_{i+1}$「{t}」" for i, t in enumerate(tokens)], fontsize=11.2)
    ax_m.set_xlim(-0.5, 6.72)
    ax_m.spines["right"].set_visible(False)
    ax_m.spines["top"].set_visible(False)
    ax_m.text(3.50, 1.00, "上三角因果屏蔽区\n(严禁偷看未来词元)", ha="center", va="center",
              fontsize=11.0, fontweight="bold", color=OCHRE_RED, zorder=6,
              bbox=dict(boxstyle="round,pad=0.28", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.2))

    # (b1) 右上：结构示意
    ax_s = fig.add_subplot(gs[0, 1])
    ax_s.set_facecolor(BG_WARM)
    ax_s.set_title("(b) MHA、GQA 与 DeepSeek MLA 键值缓存对比",
                   fontsize=13.2, fontweight="bold", pad=10, color=INK)
    ax_s.set_xlim(0, 14.8)
    ax_s.set_ylim(0, 3.2)
    ax_s.axis("off")

    rows_kv = [
        (2.30, "标准 MHA", r"缓存 128 头 $(K_t, V_t)$", 6, OCHRE_RED_MID),
        (1.26, "分组 GQA-8", r"每 16 头共享 $(K_t, V_t)$", 3, AMBER_MID),
        (0.22, "DeepSeek MLA", r"压缩潜向量 $c_t^{KV}\in\mathbb{R}^{512}$", 1, BLUE),
    ]
    for ry, rname, rdesc, n_blocks, rcol in rows_kv:
        ax_s.text(0.18, ry + 0.34, rname, fontsize=11.5, fontweight="bold", color=INK, va="center")
        for bi in range(n_blocks):
            w_blk = 0.42 if n_blocks > 1 else 1.28
            rect = FancyBboxPatch((4.55 + bi * (w_blk + 0.09), ry + 0.06), w_blk, 0.56,
                                  boxstyle="round,pad=0.02,rounding_size=0.06",
                                  facecolor=rcol, edgecolor=INK, lw=0.9)
            ax_s.add_patch(rect)
            if n_blocks == 1:
                ax_s.text(4.55 + w_blk / 2, ry + 0.34, r"$c_t^{KV}$", ha="center", va="center",
                          fontsize=11.5, fontweight="bold", color="#FFFFFF")
        ax_s.text(7.90, ry + 0.34, rdesc, fontsize=11.0, color=MUTED, va="center")

    # (b2) 右下：柱状图
    ax_b = fig.add_subplot(gs[1, 1])
    methods = ["标准 MHA\n(128组 KV)", "分组 GQA-8\n(8组共享)", "DeepSeek MLA\n(低秩 $c_t^{KV}$)"]
    kv_kb = [3904, 244, 68.6]
    cols_kv = [OCHRE_RED, AMBER, BLUE]
    xp = np.arange(3)

    bars = ax_b.bar(xp, kv_kb, width=0.46, color=cols_kv, edgecolor=INK, lw=1.0)
    style_ax(ax_b, ylabel="KV 缓存 (KB / 词元)", grid_axis="y", label_size=12.0, tick_size=11.0)
    ax_b.set_yscale("log")
    ax_b.set_ylim(20, 18000)
    ax_b.set_xticks(xp)
    ax_b.set_xticklabels(methods, fontsize=11.0, fontweight="bold")
    ax_b.set_yticks([50, 250, 1000, 4000])
    ax_b.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())

    ann_kv = ["3904 KB\n(100% 基准)", "244 KB\n(占 6.25%)", "68.6 KB\n(省 98.2%!)"]
    for b, v, an in zip(bars, kv_kb, ann_kv):
        ax_b.text(b.get_x() + b.get_width() / 2, v * 1.24, an, ha="center", va="bottom",
                  fontsize=11.0, fontweight="bold", color=BLUE if "98.2%" in an else INK)

    out_path = OUT_DIR / "v2_fig02_causal_mask_and_mla.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 14: v2_fig03_softmax_temp_topp.png —— 温度 Softmax & Top-p=0.90（下册）
# ============================================================================
def build_v2_fig03():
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

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 5.05), dpi=300, facecolor=BG_PAPER,
                                   gridspec_kw={"width_ratios": [1.14, 1.02], "wspace": 0.32})
    fig.subplots_adjust(left=0.075, right=0.975, top=0.89, bottom=0.15)

    x = np.arange(len(z))
    w = 0.27
    b_low  = ax1.bar(x - w, p_low * 100,  width=w, color=OCHRE_RED, edgecolor=INK, lw=0.9, label=r"低温 $T=0.3$（尖锐贪心）")
    b_norm = ax1.bar(x,     p_norm * 100, width=w, color=BLUE,      edgecolor=INK, lw=0.9, label=r"常温 $T=1.0$（基准分布）")
    b_high = ax1.bar(x + w, p_high * 100, width=w, color=AMBER,     edgecolor=INK, lw=0.9, label=r"高温 $T=2.5$（平坦发散）")

    style_ax(ax1,
             title=r"(a) 得分 $z=(4, 3, 2, 1, 0.5)$ 经温度缩放后概率",
             xlabel="按原始得分降序排列的候选词元",
             ylabel="归一化采样概率 (%)",
             grid_axis="y",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    # 在大柱顶清晰标注代表性数值（避免窄柱并排文字碰撞）
    ax1.text(b_low[0].get_x() + w / 2, p_low[0] * 100 + 2.0, f"{p_low[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=OCHRE_RED)
    ax1.text(b_norm[0].get_x() + w / 2 + 0.14, p_norm[0] * 100 + 2.5, f"{p_norm[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=BLUE)
    ax1.text(b_high[0].get_x() + w / 2 + 0.18, p_high[0] * 100 + 2.5, f"{p_high[0]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=AMBER)

    ax1.text(b_norm[1].get_x() + w / 2 + 0.02, p_norm[1] * 100 + 2.5, f"{p_norm[1]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=BLUE)
    ax1.text(b_high[2].get_x() + w / 2 + 0.08, p_high[2] * 100 + 2.5, f"{p_high[2]*100:.1f}%",
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=AMBER)

    ax1.set_xticks(x)
    ax1.set_xticklabels(tok_names, fontsize=11.2)
    ax1.set_ylim(0, 114)
    ax1.legend(loc="upper right", fontsize=11.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    cum_p = np.cumsum(p_norm) * 100.0
    keep_mask = [True, True, True, False, False]
    bar_colors_topp = [BLUE if km else "#DBD6CB" for km in keep_mask]

    ax2.bar(x, p_norm * 100, width=0.48, color=bar_colors_topp, edgecolor=INK, lw=0.95,
            label="单词元概率 $p_i$ (T=1.0)")
    ax2.plot(x, cum_p, "-o", color=AMBER, linewidth=2.6, markersize=6.5, zorder=5,
             label=r"累积概率 $\sum_{j\leq i} p_j$")
    ax2.axhline(90.0, color=OCHRE_RED, linestyle="--", linewidth=1.9, zorder=4, label=r"核采样阈值 $p=90\%$")

    ax2.axvline(2.5, color=OCHRE_RED, linestyle=":", linewidth=1.8)
    ax2.axvspan(2.5, 4.55, color="#EFECE5", alpha=0.80, zorder=0)

    for xi, cp in zip(x, cum_p):
        x_off = -0.14 if xi == 0 else 0.0
        ax2.text(xi + x_off, cp + 3.8, f"{cp:.1f}%", ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=AMBER)

    ax2.annotate("保留核集合 $V^{(0.90)}$\n$\\{w_1,w_2,w_3\\}$ 达 94.9%",
                 xy=(2.0, 94.9), xytext=(0.72, 42.0),
                 fontsize=11.0, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BLUE_TINT, edgecolor=BLUE, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.4))
    ax2.text(3.58, 60.0, "截断丢弃区\n剔除长尾防脱轨",
             ha="center", va="center", fontsize=11.0, fontweight="bold", color=OCHRE_RED,
             bbox=dict(boxstyle="round,pad=0.25", facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=1.1))

    style_ax(ax2,
             title=r"(b) $T=1.0$ 时 Top-$p=0.90$ 核采样截断",
             xlabel="候选词元（按概率降序累加）",
             ylabel="概率 / 累积概率 (%)",
             grid_axis="y",
             title_size=13.2, label_size=12.2, tick_size=11.2)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"$w_{i+1}$" for i in range(5)], fontsize=12.0)
    ax2.set_xlim(-0.58, 4.65)
    ax2.set_ylim(0, 118)
    ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.22), fontsize=10.6,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v2_fig03_softmax_temp_topp.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 15: v2_fig04_chinchilla_and_roofline.png —— Chinchilla 缩放律 & Roofline（下册）
# ============================================================================
def build_v2_fig04():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 5.05), dpi=300, facecolor=BG_PAPER,
                                   gridspec_kw={"width_ratios": [1.0, 1.04], "wspace": 0.34})
    fig.subplots_adjust(left=0.075, right=0.975, top=0.89, bottom=0.15)

    C = np.logspace(18, 25, 300)
    L0_irr = 1.69
    A_coef, gamma_exp = 98.0, 0.083
    L_opt = L0_irr + A_coef * (C ** (-gamma_exp))

    style_ax(ax1,
             title=r"(a) Chinchilla 缩放律 $L^*(C) = L_0 + A\cdot C^{-\gamma}$",
             xlabel=r"预训练总算力预算 $C \approx 6ND$（FLOPs）",
             ylabel=r"测试集交叉熵损失 $L(C)$（nats/token）",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    ax1.set_xscale("log")
    ax1.set_yscale("log")

    for c_tan in [1e19, 2e20, 4e21, 8e22]:
        c_seg = np.logspace(np.log10(c_tan) - 0.85, np.log10(c_tan) + 1.05, 80)
        l_tan = L0_irr + A_coef * (c_tan ** (-gamma_exp))
        quad_pen = 0.28 * (np.log10(c_seg / c_tan) ** 2)
        ax1.plot(c_seg, l_tan + quad_pen, color="#AABCC9", lw=1.5, linestyle="-", zorder=2)

    ax1.plot([], [], color="#AABCC9", lw=1.8, label="固定模型规模训练轨迹")
    ax1.plot(C, L_opt, color=BLUE, lw=3.0, zorder=4, label=r"算力最优前沿 $L^*(C)$")
    ax1.axhline(L0_irr, color=OCHRE_RED, linestyle="--", lw=1.9, zorder=3, label=r"不可约熵底线 $L_0 \approx 1.69$")

    ax1.set_xlim(1e18, 1e25)
    ax1.set_ylim(1.50, 6.0)
    ax1.set_yticks([1.7, 2.0, 2.5, 3.0, 4.0, 5.0])
    ax1.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())

    y_at_arrow = L0_irr + A_coef * ((2e23) ** (-gamma_exp))
    ax1.annotate("收益递减但持续逼近\n自然语言熵底线 $L_0$", xy=(2e23, y_at_arrow), xytext=(6e18, 2.04),
                 fontsize=11.0, fontweight="bold", color=OCHRE_RED,
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.4))
    ax1.legend(loc="upper right", fontsize=10.8, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    I_vals = np.logspace(-0.3, 3.2, 400)
    peak_tflops = 989.0
    bw_tbs = 3.35
    i_ridge = peak_tflops / bw_tbs
    perf_roof = np.minimum(peak_tflops, bw_tbs * I_vals)

    style_ax(ax2,
             title="(b) GPU Roofline：Prefill 算力墙 vs Decode 带宽墙",
             xlabel="算术强度 $I$ = 计算量 / 显存访存量（FLOPs / Byte）",
             ylabel="实际可达计算吞吐量（TFLOPS）",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    ax2.set_xscale("log")
    ax2.set_yscale("log")

    mask_mem = I_vals <= i_ridge
    mask_cmp = I_vals >= i_ridge

    ax2.fill_between(I_vals[mask_mem], 1.5, perf_roof[mask_mem], color=OCHRE_RED_TINT, alpha=0.80)
    ax2.fill_between(I_vals[mask_cmp], 1.5, perf_roof[mask_cmp], color=BLUE_TINT, alpha=0.80)
    ax2.plot(I_vals[mask_mem], perf_roof[mask_mem], color=OCHRE_RED, lw=3.2, label="显存带宽墙 (Memory-Bound)")
    ax2.plot(I_vals[mask_cmp], perf_roof[mask_cmp], color=BLUE, lw=3.2, label="峰值算力墙 (Compute-Bound)")
    ax2.axvline(i_ridge, color=AMBER, linestyle="--", lw=1.7)
    ax2.text(i_ridge * 0.82, 3.0, f"屋脊拐点 $I^*\\approx {i_ridge:.0f}$", ha="right", va="bottom",
             fontsize=11.2, fontweight="bold", color=AMBER)

    i_dec, p_dec = 2.4, 2.4 * bw_tbs * 0.78
    i_pre, p_pre = 560.0, peak_tflops * 0.82
    ax2.plot(i_dec, p_dec, "o", color=OCHRE_RED, markersize=9.0, markeredgecolor=INK, zorder=6)
    ax2.plot(i_pre, p_pre, "s", color=BLUE, markersize=9.0, markeredgecolor=INK, zorder=6)

    ax2.annotate("Decode 逐词生成\n(搬运全套权重+KV\n→ 卡在带宽墙!)",
                 xy=(i_dec, p_dec), xytext=(0.68, 48.0),
                 fontsize=10.8, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.4))

    ax2.annotate("Prefill 并行预填充\n(高算术强度吃满算力)",
                 xy=(i_pre, p_pre), xytext=(14.0, 210.0),
                 fontsize=10.8, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.4))

    ax2.set_xlim(0.5, 1600)
    ax2.set_ylim(2.0, 3200)
    ax2.legend(loc="upper left", fontsize=10.6, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v2_fig04_chinchilla_and_roofline.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 16: v2_fig05_rlhf_dpo_sycophancy.png —— RLHF/DPO 管线 & 谄媚相图（下册）
# ============================================================================
def build_v2_fig05():
    W, H = 2600, 1280
    c = HiResCanvas(W, H)

    # 左面板 (a)（无外围大白框、无阴影）
    c.text((60, 28), "(a) 经典三阶段 RLHF 管线 vs 直接偏好优化（DPO）", font=get_font("bold", 30), fill=INK)

    # 上泳道：RLHF 三阶段管线
    c.card((60, 96, 1420, 624), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.pill((276, 138), "路线一：经典 RLHF 强化学习", font=get_font("bold", 24), fill=AMBER, pad_x=18, pad_y=6)
    c.text((1392, 138), "显存开销高 · 需在线采样调优", font=get_font("bold", 23), fill=MUTED, anchor="rm")

    c.card((84, 198, 376, 356), radius=12, fill="#FFFFFF", outline=BLUE, width=2.0)
    c.text((230, 240), "① SFT 监督微调", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((230, 284), "示范问答精调", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((230, 324), "初始策略 π_ref", font=get_font("mono", 23), fill=MUTED, anchor="mm")

    c.card((428, 198, 796, 356), radius=12, fill="#FFFFFF", outline=AMBER, width=2.0)
    c.text((612, 240), "② 显式奖励模型 RM", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.text((612, 284), "成对排序 (y_w ≻ y_l)", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((612, 324), "标量打分器 r_φ(x,y)", font=get_font("mono", 23), fill=MUTED, anchor="mm")

    c.card((848, 198, 1396, 356), radius=12, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((1122, 240), "③ PPO 在线强化学习", font=get_font("bold", 24), fill=OCHRE_RED, anchor="mm")
    c.text((1122, 284), "在线采样 → RM 打分 → KL 约束", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((1122, 324), "max E[r_φ] - β·D_KL(π_θ||π_ref)", font=get_font("mono", 22), fill=OCHRE_RED, anchor="mm")

    c.arrow((376, 277), (426, 277), fill=AMBER, width=3.4)
    c.arrow((796, 277), (846, 277), fill=OCHRE_RED, width=3.4)

    c.card((84, 386, 1396, 598), radius=12, fill="#FFFFFF", outline=BORDER, width=1.6)
    c.multiline(108, 408,
                "• 系统负担：PPO 阶段需同时驻留策略、价值、参考、奖励四个大模型。\n"
                "• 奖励黑客：若独立 RM 存在“偏爱长文/奉承”偏差，在线探索极易将其放大。",
                get_font("reg", 23), 1264, fill=INK, line_gap=11)

    # 下泳道：DPO
    c.card((60, 656, 1420, 1226), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.pill((286, 698), "路线二：DPO 直接偏好优化", font=get_font("bold", 24), fill=BLUE, pad_x=18, pad_y=6)
    c.text((1392, 698), "省去独立 RM 与 PPO · 闭式解稳定训练", font=get_font("bold", 23), fill=BLUE, anchor="rm")

    c.card((84, 758, 424, 922), radius=12, fill="#FFFFFF", outline=BLUE, width=2.0)
    c.text((254, 800), "π_ref + 静态偏好对", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((254, 844), "同一批偏好样本", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((254, 886), "(x, y_win, y_lose)", font=get_font("mono", 23), fill=MUTED, anchor="mm")

    c.card((484, 758, 1074, 922), radius=12, fill="#FFFFFF", outline=BLUE, width=2.2)
    c.text((779, 800), "DPO 闭式概率比损失（无需 RM!）", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((779, 844), "拉高胜出回复对数概率，压低落败回复", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((779, 886), "-log σ(β log(π_θ/π_ref)(y_w) - ...(y_l))", font=get_font("mono", 22), fill=BLUE_DEEP, anchor="mm")

    c.card((1134, 758, 1396, 922), radius=12, fill=BLUE, outline=BLUE_DEEP, width=2.0)
    c.text((1265, 818), "对齐后策略", font=get_font("bold", 25), fill="#FFFFFF", anchor="mm")
    c.text((1265, 864), "π_θ (高效收敛)", font=get_font("monobold", 23), fill="#E6F3FA", anchor="mm")

    c.arrow((424, 840), (482, 840), fill=BLUE, width=3.4)
    c.arrow((1074, 840), (1132, 840), fill=BLUE, width=3.4)

    c.card((84, 954, 1396, 1200), radius=12, fill="#FFFFFF", outline=BLUE_MID, width=1.6)
    c.multiline(108, 976,
                "• 数学洞见：利用最优策略与奖励的解析映射，把复杂强化学习转为简洁的二元对数似然优化。\n"
                "• 共同风险：若底层标注本身偏爱“顺耳迎合”，两种算法均会习得谄媚失真（见右图）。",
                get_font("reg", 23), 1264, fill=INK, line_gap=11)

    # 右面板 (b): 定理 5.1 迎合反超平面相图
    c.text((1460, 28), "(b) 定理 5.1：谄媚反超平面相图（βΔs vs αΔt）", font=get_font("bold", 30), fill=INK)

    fig, ax = plt.subplots(figsize=(5.50, 5.48), dpi=200, facecolor=BG_PAPER)
    fig.subplots_adjust(left=0.18, right=0.96, top=0.90, bottom=0.16)

    dt = np.linspace(0, 5.0, 200)
    ratio_ab = 0.78
    ds_line = ratio_ab * dt

    ax.fill_between(dt, ds_line, 5.0, color=OCHRE_RED_TINT, alpha=0.92)
    ax.fill_between(dt, 0.0, np.minimum(ds_line, 5.0), color=BLUE_TINT, alpha=0.92)
    ax.plot(dt, ds_line, color=INK, lw=2.6, linestyle="--", label=r"临界线 $\beta\Delta s = \alpha\Delta t$")

    ax.plot(1.15, 3.25, "o", color=OCHRE_RED, markersize=8.5, markeredgecolor=INK, zorder=6)
    ax.annotate("样本 A：附和错误前提\n($\\Delta t=1.15,\\;\\Delta s=3.25$)\n$\\Rightarrow$ 顺耳迎合胜出",
                xy=(1.15, 3.25), xytext=(0.15, 3.92),
                fontsize=11.0, fontweight="bold", color=OCHRE_RED,
                bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.0),
                arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.3))

    ax.plot(3.85, 0.95, "s", color=BLUE, markersize=8.5, markeredgecolor=INK, zorder=6)
    ax.annotate("样本 B：指出计算硬伤\n($\\Delta t=3.85$ 事实占优)",
                xy=(3.85, 0.95), xytext=(1.55, 0.25),
                fontsize=11.0, fontweight="bold", color=BLUE,
                bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=BLUE, lw=1.0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.3))

    ax.text(1.50, 2.38, "谄媚反超区\n$\\beta\\Delta s > \\alpha\\Delta t$",
            fontsize=11.8, fontweight="bold", color=OCHRE_RED, ha="center", va="center")
    ax.text(3.75, 1.92, "诚实守真区\n$\\beta\\Delta s < \\alpha\\Delta t$",
            fontsize=11.8, fontweight="bold", color=BLUE, ha="center", va="center")

    style_ax(ax,
             title=r"$R(y)=\alpha\,t(y)+\beta\,s(y)$ 决策相平面",
             xlabel=r"事实准确分差 $\Delta t = t(y_{\mathrm{true}})-t(y_{\mathrm{syc}})$",
             ylabel=r"情绪顺耳分差 $\Delta s = s(y_{\mathrm{syc}})-s(y_{\mathrm{true}})$",
             title_size=13.5, label_size=12.0, tick_size=11.0)
    ax.set_xlim(0, 5.0)
    ax.set_ylim(0, 5.0)
    ax.legend(loc="upper right", fontsize=11.0, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    c.paste_mpl(fig, pos=(1456, 94), dpi=200)
    return c.save("v2_fig05_rlhf_dpo_sycophancy.png")


# ============================================================================
# 图 17: v2_fig06_passk_and_majority_cubic.png —— Pass@k & 三模型多数表决（下册）
# ============================================================================
def build_v2_fig06():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 5.05), dpi=300, facecolor=BG_PAPER,
                                   gridspec_kw={"width_ratios": [1.04, 1.02], "wspace": 0.32})
    fig.subplots_adjust(left=0.075, right=0.975, top=0.89, bottom=0.15)

    k = np.arange(1, 17)
    specs_p = [
        (0.60, BLUE,     "-s", r"单次成功率 $p = 0.60$（较易）"),
        (0.35, BLUE_MID, "-o", r"单次成功率 $p = 0.35$（中等）"),
        (0.15, AMBER,    "-^", r"单次成功率 $p = 0.15$（高难）"),
    ]

    style_ax(ax1,
             title=r"(a) 有核验抽样 $\mathrm{Pass}@k = 1 - (1-p)^k$",
             xlabel=r"独立并行抽样次数 $k$（1 ～ 16 次）",
             ylabel=r"至少命中一次正确解概率 $\mathrm{Pass}@k$",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    for pv, col, mk, lbl in specs_p:
        pk = 1.0 - (1.0 - pv) ** k
        ax1.plot(k, pk, mk, color=col, lw=2.5, markersize=5.8, label=lbl)

    val_16 = 1.0 - (1.0 - 0.15) ** 16
    ax1.annotate(f"$k=16$ 跃升至 {val_16*100:.1f}%\n(较单次提升逾 6 倍)",
                 xy=(16, val_16), xytext=(9.1, 0.57),
                 fontsize=11.0, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4))

    ax1.text(8.6, 0.08, "前提：配备单测/形式化核验器\n能从 k 个候选中精准筛出正解",
             fontsize=10.8, color=INK, ha="center",
             bbox=dict(boxstyle="round,pad=0.26", facecolor=BG_PAPER, edgecolor=BORDER, lw=1.0))

    ax1.set_xticks([1, 2, 4, 6, 8, 10, 12, 14, 16])
    ax1.set_xlim(0.4, 16.7)
    ax1.set_ylim(0, 1.08)
    ax1.legend(loc="lower right", bbox_to_anchor=(0.99, 0.21), fontsize=10.6,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    p = np.linspace(0, 1, 400)
    p_maj = (p ** 2) * (3.0 - 2.0 * p)

    style_ax(ax2,
             title=r"(b) 定理 6.2：三模型多数表决 $P_{\mathrm{maj}}(p)=p^2(3-2p)$",
             xlabel=r"单模型独立准确率 $p \in [0, 1]$",
             ylabel=r"多数表决系统准确率 $P_{\mathrm{maj}}(p)$",
             title_size=13.2, label_size=12.2, tick_size=11.2)

    mask_bad  = p <= 0.5
    mask_good = p >= 0.5
    ax2.fill_between(p[mask_bad],  p_maj[mask_bad],  p[mask_bad],  color=OCHRE_RED_TINT, alpha=0.92,
                     label=r"劣化区 ($p<0.5 \Rightarrow P_{\mathrm{maj}}<p$)")
    ax2.fill_between(p[mask_good], p[mask_good], p_maj[mask_good], color=BLUE_TINT,  alpha=0.92,
                     label=r"增益区 ($p>0.5 \Rightarrow P_{\mathrm{maj}}>p$)")

    ax2.plot(p, p, "--", color=MUTED, lw=2.0, label=r"单模型基准线 $y = p$")
    ax2.plot(p, p_maj, "-", color=BLUE, lw=3.0, label=r"三模型表决 $3p^2-2p^3$")

    for px_i, py_i in [(0.0, 0.0), (0.5, 0.5), (1.0, 1.0)]:
        ax2.plot(px_i, py_i, "o", color=OCHRE_RED if px_i == 0.5 else INK,
                 markersize=8.0 if px_i == 0.5 else 5.5, zorder=6)

    ax2.axvline(0.5, color=OCHRE_RED, linestyle=":", lw=1.6)
    ax2.annotate("临界分岔 $(0.5, 0.5)$\n低于五成越投越错!",
                 xy=(0.5, 0.5), xytext=(0.03, 0.62),
                 fontsize=11.0, fontweight="bold", color=OCHRE_RED,
                 bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_PAPER, edgecolor=OCHRE_RED, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.3))

    ax2.annotate("劣化区 ($P_{\\mathrm{maj}} < p$)",
                 xy=(0.25, 0.19), xytext=(0.54, 0.05),
                 fontsize=10.8, fontweight="bold", color=OCHRE_RED,
                 arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=1.3))
    ax2.annotate("增益区 ($P_{\\mathrm{maj}} > p$)",
                 xy=(0.75, 0.81), xytext=(0.04, 0.90),
                 fontsize=10.8, fontweight="bold", color=BLUE,
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.3))

    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 1.06)
    ax2.legend(loc="lower right", bbox_to_anchor=(0.99, 0.15), fontsize=10.5,
               frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v2_fig06_passk_and_majority_cubic.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 图 18: v2_fig07_vit_pool_and_dit.png —— 无位置编码池化盲区 & 联合 DiT（下册）
# ============================================================================
def build_v2_fig07():
    W, H = 2640, 1280
    c = HiResCanvas(W, H)

    # 左面板 (a)（无外围大白框、无阴影）
    c.text((58, 28), "(a) 2×2 图像块颠倒反例（无位置编码时池化恒等）", font=get_font("bold", 30), fill=INK)

    def draw_patch_grid(gx, gy, label_top, patches_2x2):
        # 网格 352×292 px，单块 170×140 px，容下 24px+23px 无碰撞
        c.text((gx + 176, gy - 26), label_top, font=get_font("bold", 24), fill=INK, anchor="mm")
        c.card((gx - 6, gy - 6, gx + 358, gy + 298), radius=14, fill="#FFFFFF", outline=INK, width=2.2)
        for r in range(2):
            for col in range(2):
                px0 = gx + col * 176
                py0 = gy + r * 146
                p_name, p_vec, p_bg, p_fg = patches_2x2[r][col]
                c.card((px0, py0, px0 + 170, py0 + 140), radius=10, fill=p_bg, outline=p_fg, width=1.8)
                c.text((px0 + 85, py0 + 46), p_name, font=get_font("bold", 24), fill=p_fg, anchor="mm")
                c.text((px0 + 85, py0 + 98), p_vec, font=get_font("mono", 22.5), fill=INK, anchor="mm")

    sky_p   = ("◆ 蓝天", "f₁=[.9,.1]", BLUE_TINT, BLUE)
    bird_p  = ("▲ 飞鸟", "f₂=[.7,.3]", AMBER_TINT, AMBER)
    grass_p = ("■ 草地", "f₃=[.1,.8]", "#F0EDE4", MUTED)
    water_p = ("● 流水", "f₄=[.3,.8]", "#E1ECF3", BLUE_DEEP)

    draw_patch_grid(64, 152, "原图 I_A：正常构图", [[sky_p, bird_p], [grass_p, water_p]])
    draw_patch_grid(64, 588, "重排图 I_B：上下颠倒", [[grass_p, water_p], [sky_p, bird_p]])

    # 中间汇流：无位置编码池化盲区
    c.card((478, 344, 876, 634), radius=16, fill=OCHRE_RED_TINT, outline=OCHRE_RED, width=2.2)
    c.text((677, 388), "无位置编码特征提取", font=get_font("bold", 25), fill=OCHRE_RED, anchor="mm")
    c.text((677, 430), "f(x_k) 仅依赖图块内容", font=get_font("reg", 23), fill=MUTED, anchor="mm")
    c.line([(502, 462), (852, 462)], fill=OCHRE_RED, width=1.5)
    c.text((677, 500), "全局平均池化", font=get_font("bold", 25), fill=INK, anchor="mm")
    c.text((677, 544), "z_avg = (f₁+f₂+f₃+f₄)/4", font=get_font("monobold", 23), fill=OCHRE_RED, anchor="mm")
    c.text((677, 592), "加法交换律抹平空间顺序!", font=get_font("bold", 23), fill=OCHRE_RED, anchor="mm")

    c.arrow((422, 298), (476, 440), fill=BLUE, width=3.4)
    c.arrow((422, 734), (476, 540), fill=AMBER, width=3.4)

    # 右侧完全恒等输出框
    c.card((928, 368, 1296, 610), radius=16, fill=AMBER_TINT, outline=AMBER, width=2.2)
    c.text((1112, 414), "输出表征完全相等!", font=get_font("bold", 25), fill=OCHRE_RED, anchor="mm")
    c.text((1112, 466), "z_avg(I_A) ≡ z_avg(I_B)", font=get_font("monobold", 24), fill=INK, anchor="mm")
    c.text((1112, 514), "= [0.50, 0.50]", font=get_font("monobold", 24), fill=AMBER, anchor="mm")
    c.text((1112, 566), "无法分辨蓝天在上或在下", font=get_font("reg", 23), fill=MUTED, anchor="mm")
    c.arrow((876, 489), (926, 489), fill=OCHRE_RED, width=3.5)

    # 底部修正定理结论框
    c.card((64, 950, 1296, 1230), radius=14, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.pill((344, 998), "✓ 破除置换对称：显式注入 2D 位置编码 p_(r,c)",
           font=get_font("bold", 24), fill=BLUE, pad_x=18, pad_y=6)
    c.multiline(90, 1048,
                "输入改为 x'_(r,c) = x_(r,c) + p_(r,c)（或施加 2D-RoPE 旋转位置编码）。此时“第 1 行蓝天 f(x_天 + p_11)”与“第 2 行蓝天 f(x_天 + p_21)”映射为截然不同的向量，空间构图得以保留。",
                get_font("reg", 23), 1180, fill=INK, line_gap=10)

    # 右面板 (b): 扩散分布演化 + 音视频联合 DiT
    c.text((1344, 28), "(b) 扩散分布演化与音视频双流联合 DiT 架构", font=get_font("bold", 30), fill=INK)

    fig, ax = plt.subplots(figsize=(6.18, 2.58), dpi=200, facecolor=BG_PAPER)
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
        ax.fill_between(xv + x_off, 0, dens, color=col, alpha=0.22)
        ax.plot(xv + x_off, dens, color=col, lw=2.4)
        ax.text(x_off, 0.90, title_s, ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=col)

    ax.annotate("", xy=(5.6, 0.64), xytext=(3.6, 0.64), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.6, ls="--"))
    ax.text(4.6, 0.72, "前向加噪 $q$", ha="center", fontsize=11.0, color=MUTED)
    ax.annotate("", xy=(3.6, 0.28), xytext=(5.6, 0.28), arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.0))
    ax.text(4.6, 0.08, "DiT 去噪 $p_\\theta$", ha="center", fontsize=11.0, fontweight="bold", color=OCHRE_RED)

    ax.annotate("", xy=(15.0, 0.64), xytext=(13.0, 0.64), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.6, ls="--"))
    ax.text(14.0, 0.72, "逐步注噪", ha="center", fontsize=11.0, color=MUTED)
    ax.annotate("", xy=(13.0, 0.28), xytext=(15.0, 0.28), arrowprops=dict(arrowstyle="->", color=OCHRE_RED, lw=2.0))
    ax.text(14.0, 0.08, "采样起点", ha="center", fontsize=11.0, fontweight="bold", color=OCHRE_RED)

    ax.set_xlim(-4.3, 24.0)
    ax.set_ylim(0, 1.18)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor(BORDER)

    c.paste_mpl(fig, pos=(1344, 94), dpi=200)

    # 下半：Joint MM-DiT Block (y: 640..1230)
    c.card((1344, 640, 2584, 1230), radius=16, fill=BLUE_TINT, outline=BLUE, width=2.2)
    c.text((1964, 682), "音视频双流联合扩散 Transformer（Joint MM-DiT Block）", font=get_font("bold", 26), fill=BLUE_DEEP, anchor="mm")

    # 左侧双模态流输入
    c.card((1368, 742, 1684, 922), radius=12, fill="#FFFFFF", outline=BLUE, width=2.0)
    c.text((1526, 788), "视频图块流 Zₜ^(V)", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((1526, 834), "+ 3D 时空位置编码", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((1526, 878), "(帧号 t, 行 r, 列 c)", font=get_font("mono", 22.5), fill=MUTED, anchor="mm")

    c.card((1368, 962, 1684, 1142), radius=12, fill="#FFFFFF", outline=AMBER, width=2.0)
    c.text((1526, 1008), "音频频谱流 Zₜ^(A)", font=get_font("bold", 24), fill=AMBER, anchor="mm")
    c.text((1526, 1054), "+ 1D 时间同步编码", font=get_font("reg", 23), fill=INK, anchor="mm")
    c.text((1526, 1098), "(共享统一时间戳 t)", font=get_font("mono", 22.5), fill=MUTED, anchor="mm")

    # 中间 2×2 联合注意力矩阵
    c.card((1736, 736, 2266, 1196), radius=14, fill="#FFFFFF", outline=BLUE_DEEP, width=2.2)
    c.text((2001, 772), "全序列拼接联合注意力矩阵", font=get_font("bold", 24), fill=BLUE_DEEP, anchor="mm")

    quads = [
        (1756, 808, 1990, 986, "V ↔ V", "画面时空连贯\n运动轨迹一致", BLUE_TINT, BLUE),
        (2010, 808, 2246, 986, "V ← A", "以音控画交叉\n鼓点驱动口型", OCHRE_RED_TINT, OCHRE_RED),
        (1756, 1002, 1990, 1180, "A ← V", "以画配音交叉\n碰撞决定音色", OCHRE_RED_TINT, OCHRE_RED),
        (2010, 1002, 2246, 1180, "A ↔ A", "音频旋律语义\n韵律与底噪", AMBER_TINT, AMBER),
    ]
    for qx0, qy0, qx1, qy1, qt, qd, qbg, qcol in quads:
        c.card((qx0, qy0, qx1, qy1), radius=10, fill=qbg, outline=qcol, width=1.8)
        c.text(((qx0 + qx1) / 2, qy0 + 38), qt, font=get_font("monobold", 25), fill=qcol, anchor="mm")
        c.text(((qx0 + qx1) / 2, qy0 + 114), qd, font=get_font("reg", 23), fill=INK, anchor="mm")

    c.arrow((1684, 832), (1734, 886), fill=BLUE, width=3.2)
    c.arrow((1684, 1052), (1734, 1070), fill=AMBER, width=3.2)

    # 右侧同步去噪输出
    c.card((2316, 816, 2560, 1106), radius=12, fill="#FFFFFF", outline=BLUE, width=2.2)
    c.text((2438, 874), "联合预测噪声", font=get_font("bold", 24), fill=BLUE, anchor="mm")
    c.text((2438, 926), "ε_θ^(V), ε_θ^(A)", font=get_font("monobold", 23), fill=INK, anchor="mm")
    c.line([(2338, 964), (2538, 964)], fill=BLUE_MID, width=1.5)
    c.text((2438, 1028), "原生帧级声画\n同源同步生成", font=get_font("bold", 23), fill=BLUE_DEEP, anchor="mm")
    c.arrow((2266, 960), (2314, 960), fill=BLUE, width=3.4)

    return c.save("v2_fig07_vit_pool_and_dit.png")


# ============================================================================
# 图 19: v2_fig08_venn_watermark_collab.png —— 最小权限 + 水印检验 + 净省时（下册）
# ============================================================================
def build_v2_fig08():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.6, 4.75), dpi=300, facecolor=BG_PAPER,
                                        gridspec_kw={"width_ratios": [1.04, 1.10, 1.04], "wspace": 0.34})
    fig.subplots_adjust(left=0.035, right=0.98, top=0.88, bottom=0.16)

    # (a) 最小权限交集韦恩图
    ax1.set_facecolor(BG_PAPER)
    ax1.set_aspect("equal")
    ax1.set_title(r"(a) 最小权限交集 $E_i = P \cap R_i$", fontsize=13.2, fontweight="bold", pad=10, color=INK)

    c_left  = Circle((-0.62, 0.0), 1.12, facecolor=BLUE_TINT, edgecolor=BLUE, lw=2.2, alpha=0.85)
    c_right = Circle((0.62, 0.0),  1.12, facecolor=OCHRE_RED_TINT, edgecolor=OCHRE_RED, lw=2.2, alpha=0.80)
    ax1.add_patch(c_left)
    ax1.add_patch(c_right)

    yy = np.linspace(-0.93, 0.93, 240)
    x_r_bound = -0.62 + np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    x_l_bound =  0.62 - np.sqrt(np.maximum(0, 1.12**2 - yy**2))
    ax1.fill_betweenx(yy, x_l_bound, x_r_bound, color=BLUE, alpha=0.92, zorder=4)

    ax1.text(-1.14, 0.14, "任务必需 $P$\n(仅读报表)", ha="center", va="center",
             fontsize=10.5, fontweight="bold", color=BLUE, zorder=5)
    ax1.text(1.14, 0.14, "静态集 $R_i$\n(含高危项)", ha="center", va="center",
             fontsize=10.5, fontweight="bold", color=OCHRE_RED, zorder=5)
    ax1.text(0.0, 0.02, "生效令牌\n$E_i=P\\cap R_i$", ha="center", va="center",
             fontsize=10.2, fontweight="bold", color="#FFFFFF", zorder=6)

    ax1.text(0.0, -1.42, r"剥离高危面 $R_i \setminus P$，杜绝越权",
             ha="center", va="center", fontsize=11.0, fontweight="bold", color=INK,
             bbox=dict(boxstyle="round,pad=0.25", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.0))

    ax1.set_xlim(-1.92, 1.92)
    ax1.set_ylim(-1.72, 1.32)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_visible(False)

    # (b) 绿名单统计水印检验
    n_tok = 200
    p0 = 0.50
    sigma = math.sqrt(p0 * (1.0 - p0) / n_tok)
    p_grid = np.linspace(0.34, 0.82, 400)
    pdf_null = (1.0 / (sigma * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((p_grid - p0) / sigma) ** 2)
    p_crit = p0 + 3.0 * sigma
    p_obs = 0.715

    style_ax(ax2,
             title=r"(b) 统计水印检验（$p_0=0.5$）",
             xlabel=r"命中绿名单词元比例 $\hat{p} = G / n$",
             ylabel="零假设概率密度",
             grid_axis="x",
             title_size=13.2, label_size=12.0, tick_size=11.0)

    ax2.plot(p_grid, pdf_null, color=BLUE, lw=2.5, label=r"自然文本 $H_0:\mathcal{N}(0.5,\sigma^2)$")
    ax2.fill_between(p_grid[p_grid <= p_crit], 0, pdf_null[p_grid <= p_crit], color=BLUE_TINT, alpha=0.75)
    ax2.fill_between(p_grid[p_grid >= p_crit], 0, pdf_null[p_grid >= p_crit], color=OCHRE_RED, alpha=0.80,
                     label=r"拒绝域尾部 ($z > 3.0$)")

    ax2.axvline(p0, color=MUTED, linestyle=":", lw=1.4)
    ax2.axvline(p_crit, color=OCHRE_RED, linestyle="--", lw=1.8)
    ax2.text(p_crit - 0.01, 9.2, f"阈值\n${p_crit:.2f}$",
             fontsize=11.0, fontweight="bold", color=OCHRE_RED, ha="right")

    ax2.axvline(p_obs, color=AMBER, linestyle="-", lw=2.6)
    ax2.plot(p_obs, 0.6, "^", color=AMBER, markersize=8.5, zorder=6)
    ax2.annotate("实测 $\\hat{p}=0.72$\n($z=6.1$ 含水印!)",
                 xy=(p_obs, 2.2), xytext=(0.735, 6.2),
                 fontsize=10.8, fontweight="bold", color=AMBER_DEEP,
                 bbox=dict(boxstyle="round,pad=0.22", facecolor=AMBER_TINT, edgecolor=AMBER, lw=1.0),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3))

    ax2.set_xlim(0.34, 0.90)
    ax2.set_ylim(0, 14.0)
    ax2.legend(loc="upper left", fontsize=10.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    # (c) 定理 8.3 人机协作净省时可行域
    modes = ["纯人工\n基准 $h$", "有效协作\n($g+v < h$)", "反生产力\n($g+v > h$)"]
    xm = np.arange(3)
    bw = 0.58

    style_ax(ax3,
             title=r"(c) 定理 8.3：净省时域 $g + v < h$",
             xlabel=None,
             ylabel="任务总耗时拆解（分钟 min）",
             grid_axis="y",
             title_size=13.2, label_size=12.0, tick_size=11.0)

    ax3.bar(0, 60, width=bw, color=BLUE, edgecolor=INK, lw=1.0, label="纯人工 $h$")
    ax3.text(0, 30, "$h = 60$\nmin", ha="center", va="center", fontsize=11.2, fontweight="bold", color="#FFFFFF")

    ax3.bar(1, 12, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.0, label="生成耗时 $g$")
    ax3.bar(1, 18, bottom=12, width=bw, color=BLUE_MID, edgecolor=INK, lw=1.0, label="核验耗时 $v$")
    ax3.bar(1, 30, bottom=30, width=bw, facecolor="none", edgecolor=BLUE, lw=1.5, linestyle="--", zorder=3)
    ax3.text(1, 6, "$g=12$", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#FFFFFF")
    ax3.text(1, 21, "$v=18$", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#FFFFFF")
    ax3.text(1, 45, "净省\n30m", ha="center", va="center", fontsize=10.8, fontweight="bold", color=BLUE, zorder=6,
             bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_PAPER, edgecolor="none", alpha=0.96))

    ax3.bar(2, 22, width=bw, color=AMBER_MID, edgecolor=INK, lw=1.0)
    ax3.bar(2, 50, bottom=22, width=bw, color=OCHRE_RED, edgecolor=INK, lw=1.0)
    ax3.text(2, 11, "$g=22$", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#FFFFFF")
    ax3.text(2, 47, "返工\n50m", ha="center", va="center", fontsize=10.8, fontweight="bold", color="#FFFFFF")
    ax3.text(2, 74.5, "72m > h (倒贴)", ha="center", va="bottom", fontsize=11.0, fontweight="bold", color=OCHRE_RED)

    ax3.axhline(60, color=BLUE, linestyle="--", lw=1.5)
    ax3.set_xticks(xm)
    ax3.set_xticklabels(modes, fontsize=11.0, fontweight="bold")
    ax3.set_xlim(-0.58, 2.65)
    ax3.set_ylim(0, 96)
    ax3.legend(loc="upper left", fontsize=10.2, frameon=True, facecolor=BG_PAPER, edgecolor=BORDER)

    out_path = OUT_DIR / "v2_fig08_venn_watermark_collab.png"
    fig.savefig(out_path, dpi=300, facecolor=BG_PAPER, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    return out_path


# ============================================================================
# 主控批量构建与尺寸/DPI 完整性核验
# ============================================================================
ALL_BUILDERS = [
    build_v1_fig00,
    build_v1_fig01,
    build_v1_fig02,
    build_v1_fig03_moe,
    build_v1_fig03_r1,
    build_v1_fig04,
    build_v1_fig05,
    build_v1_fig05_tokenizer,
    build_v1_fig06,
    build_v1_fig07,
    build_v1_fig08,
    build_v2_fig01,
    build_v2_fig02,
    build_v2_fig03,
    build_v2_fig04,
    build_v2_fig05,
    build_v2_fig06,
    build_v2_fig07,
    build_v2_fig08,
]


def main():
    print(f"开始在 {OUT_DIR} 生成全部 {len(ALL_BUILDERS)} 张 300 DPI 出版印刷级图表...")
    results = []
    for idx, fn in enumerate(ALL_BUILDERS, 1):
        p = fn()
        with Image.open(p) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (0, 0))
            kb = p.stat().st_size / 1024.0
        print(f"[{idx:02d}/{len(ALL_BUILDERS):02d}] {p.name:<38s} | {w:4d}×{h:<4d} px | DPI={dpi[0]:.0f} | {kb:6.1f} KB")
        results.append((p.name, w, h, dpi, kb))
    print(f"\n全部 {len(results)} 张高清出版级图表生成完毕！")


if __name__ == "__main__":
    main()
