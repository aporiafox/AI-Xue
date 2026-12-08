# -*- coding: utf-8 -*-
"""
Generate GitHub README preview images (assets/preview/*.jpg)
and 3:4 social-media high-res 9-picture pack (promo/xhs_9pics/*.png)
directly from the finalized 《AI学》 Vol 1 & Vol 2 PDFs.
"""
import argparse
import os
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOL1_PDF = os.path.join(ROOT, "output", "AI学_必修第一册_上册.pdf")
VOL2_PDF = os.path.join(ROOT, "output", "AI学_必修第二册_下册.pdf")
VOL2_EN_PDF = os.path.join(ROOT, "output", "AI-Xue-Vol2-EN.pdf")

PREVIEW_DIR = os.path.join(ROOT, "assets", "preview")
XHS_DIR = os.path.join(ROOT, "promo", "xhs_9pics")

BG_PREVIEW = (247, 244, 238)      # #F7F4EE
BG_XHS = (248, 245, 238)          # #F8F5EE
INK_DARK = (30, 32, 36)
INK_MUTED = (98, 94, 88)
GOLD_ACCENT = (140, 94, 34)       # #8C5E22
BLUE_ACCENT = (44, 100, 133)      # #2C6485
BORDER_WARM = (224, 216, 202)


def find_pdftoppm() -> str:
    candidates = [
        shutil.which("pdftoppm"),
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\pdftoppm.EXE"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise RuntimeError("pdftoppm not found.")


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    win_fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    if bold:
        candidates = [
            os.path.join(win_fonts, "msyhbd.ttc"),
            os.path.join(win_fonts, "simhei.ttf"),
            os.path.join(win_fonts, "STZHONGS.TTF"),
            os.path.join(win_fonts, "simsun.ttc"),
        ]
    else:
        candidates = [
            os.path.join(win_fonts, "msyh.ttc"),
            os.path.join(win_fonts, "simsun.ttc"),
            os.path.join(win_fonts, "simhei.ttf"),
            os.path.join(win_fonts, "STZHONGS.TTF"),
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_pdf_page(pdftoppm_exe: str, pdf_path: str, page_num: int, dpi: int, tmpdir: str, tag: str) -> Image.Image:
    prefix = os.path.join(tmpdir, f"{tag}_p{page_num}")
    cmd = [
        pdftoppm_exe,
        "-png",
        "-r", str(dpi),
        "-f", str(page_num),
        "-l", str(page_num),
        "-singlefile",
        pdf_path,
        prefix,
    ]
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out_png = f"{prefix}.png"
    with Image.open(out_png) as im:
        return im.convert("RGB")


def paste_with_shadow(
    canvas: Image.Image,
    img: Image.Image,
    pos: tuple[int, int],
    target_size: tuple[int, int],
    shadow_offset: tuple[int, int] = (0, 10),
    shadow_blur: int = 18,
    shadow_alpha: int = 58,
    border_color: tuple[int, int, int] | None = BORDER_WARM,
) -> tuple[int, int, int, int]:
    resized = img.resize(target_size, Image.Resampling.LANCZOS)
    w, h = target_size
    x, y = pos

    pad = shadow_blur * 2 + 10
    sh = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    draw_sh = ImageDraw.Draw(sh)
    draw_sh.rectangle(
        [pad, pad, pad + w, pad + h],
        fill=(28, 24, 18, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))

    canvas_rgba = canvas.convert("RGBA")
    canvas_rgba.alpha_composite(sh, (x - pad + shadow_offset[0], y - pad + shadow_offset[1]))
    canvas.paste(canvas_rgba.convert("RGB"))
    canvas.paste(resized, (x, y))

    if border_color is not None:
        d = ImageDraw.Draw(canvas)
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=border_color, width=2)
    return (x, y, x + w, y + h)


def fit_size(src_size: tuple[int, int], max_w: int, max_h: int) -> tuple[int, int]:
    sw, sh = src_size
    scale = min(max_w / sw, max_h / sh)
    return (int(round(sw * scale)), int(round(sh * scale)))


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, center_x: int, y: int, font: ImageFont.FreeTypeFont, fill: tuple[int, int, int]) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((center_x - tw // 2, y), text, font=font, fill=fill)
    return th


def build_cover_showcase(pdftoppm_exe: str, tmpdir: str) -> str:
    v1 = render_pdf_page(pdftoppm_exe, VOL1_PDF, 1, 180, tmpdir, "v1")
    v2 = render_pdf_page(pdftoppm_exe, VOL2_PDF, 1, 180, tmpdir, "v2")

    W, H = 1600, 1080
    canvas = Image.new("RGB", (W, H), BG_PREVIEW)
    draw = ImageDraw.Draw(canvas)

    # Subtle warm top accent bar
    draw.rectangle([0, 0, W, 6], fill=GOLD_ACCENT)
    draw.rectangle([W // 2, 0, W, 6], fill=BLUE_ACCENT)

    book_w, book_h = fit_size(v1.size, 620, 880)
    gap = 90
    start_x = (W - (book_w * 2 + gap)) // 2
    top_y = 66

    paste_with_shadow(canvas, v1, (start_x, top_y), (book_w, book_h), shadow_offset=(0, 14), shadow_blur=24, shadow_alpha=68)
    paste_with_shadow(canvas, v2, (start_x + book_w + gap, top_y), (book_w, book_h), shadow_offset=(0, 14), shadow_blur=24, shadow_alpha=68)

    f_sub = load_font(26, bold=True)
    draw_centered_text(
        draw,
        "必修 第一册（97页 · 谱系与交互通识）   |   必修 第二册（81页 · 高中数学微定理）",
        W // 2,
        top_y + book_h + 44,
        f_sub,
        INK_DARK,
    )

    out_path = os.path.join(PREVIEW_DIR, "cover_showcase.jpg")
    canvas.save(out_path, format="JPEG", quality=88, optimize=True)
    return out_path


def build_spread_grid(
    pdftoppm_exe: str,
    tmpdir: str,
    pdf_path: str,
    tag: str,
    pages_info: list[tuple[int, str]],
    header_title: str,
    accent_color: tuple[int, int, int],
    out_filename: str,
) -> str:
    W, H = 1600, 2060
    canvas = Image.new("RGB", (W, H), BG_PREVIEW)
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W, 8], fill=accent_color)
    f_title = load_font(34, bold=True)
    f_label = load_font(22, bold=True)
    draw_centered_text(draw, header_title, W // 2, 34, f_title, INK_DARK)

    margin_x = 74
    col_gap = 64
    top_y = 108
    row_gap = 68
    cell_w = (W - margin_x * 2 - col_gap) // 2
    cell_h = 880

    for idx, (pno, label) in enumerate(pages_info):
        r = idx // 2
        c = idx % 2
        img = render_pdf_page(pdftoppm_exe, pdf_path, pno, 160, tmpdir, tag)
        pw, ph = fit_size(img.size, cell_w, cell_h - 44)
        cx = margin_x + c * (cell_w + col_gap) + (cell_w - pw) // 2
        cy = top_y + r * (cell_h + row_gap)
        paste_with_shadow(canvas, img, (cx, cy), (pw, ph), shadow_offset=(0, 10), shadow_blur=18, shadow_alpha=54)
        draw_centered_text(draw, label, cx + pw // 2, cy + ph + 16, f_label, accent_color)

    out_path = os.path.join(PREVIEW_DIR, out_filename)
    canvas.save(out_path, format="JPEG", quality=88, optimize=True)
    return out_path


def build_xhs_cover_poster(pdftoppm_exe: str, tmpdir: str) -> str:
    v1 = render_pdf_page(pdftoppm_exe, VOL1_PDF, 1, 200, tmpdir, "xhs_v1")
    v2 = render_pdf_page(pdftoppm_exe, VOL2_PDF, 1, 200, tmpdir, "xhs_v2")

    W, H = 1200, 1600
    canvas = Image.new("RGB", (W, H), BG_XHS)
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W // 2, 10], fill=GOLD_ACCENT)
    draw.rectangle([W // 2, 0, W, 10], fill=BLUE_ACCENT)

    f_kicker = load_font(26, bold=True)
    f_h1 = load_font(54, bold=True)
    f_sub = load_font(28, bold=False)
    f_foot = load_font(24, bold=True)

    # Top pill badge
    badge_text = "双册 178 页 · CC BY-NC-SA 4.0 免费开源"
    bw = draw.textbbox((0, 0), badge_text, font=f_kicker)[2] + 52
    bx0 = (W - bw) // 2
    draw.rounded_rectangle([bx0, 56, bx0 + bw, 106], radius=25, fill=(240, 232, 214), outline=GOLD_ACCENT, width=2)
    draw_centered_text(draw, badge_text, W // 2, 65, f_kicker, GOLD_ACCENT)

    draw_centered_text(draw, "写了一套高中生也能看懂的", W // 2, 138, f_h1, INK_DARK)
    draw_centered_text(draw, "《AI学》上下册实验教材", W // 2, 208, f_h1, INK_DARK)
    draw_centered_text(draw, "上册看故事认指纹 · 下册用高中数学算清大模型边界", W // 2, 288, f_sub, INK_MUTED)

    # Two staggered book covers
    cw, ch = fit_size(v1.size, 520, 760)
    paste_with_shadow(canvas, v1, (90, 390), (cw, ch), shadow_offset=(-6, 16), shadow_blur=24, shadow_alpha=68)
    paste_with_shadow(canvas, v2, (W - 90 - cw, 455), (cw, ch), shadow_offset=(6, 18), shadow_blur=24, shadow_alpha=72)

    # Bottom highlights strip
    draw.rounded_rectangle([72, 1340, W - 72, 1510], radius=18, fill=(255, 253, 249), outline=BORDER_WARM, width=2)
    draw_centered_text(draw, "必修 第一册（97页）：9位AI拟人向导 × 五家话风 × 壳核剥离 × 著作权思辨", W // 2, 1368, f_foot, GOLD_ACCENT)
    draw_centered_text(draw, "必修 第二册（81页）：只用向量、概率与不等式，推导 20 条硬核微定理", W // 2, 1418, f_foot, BLUE_ACCENT)
    draw_centered_text(draw, "GitHub 开源仓库：aporiafox/AI-Xue（含全书 PDF + Typst 排版源码）", W // 2, 1466, load_font(21, bold=False), INK_MUTED)

    out_path = os.path.join(XHS_DIR, "01_双册封面杀.png")
    canvas.save(out_path, format="PNG", optimize=True)
    return out_path


def build_xhs_single_page_card(
    pdftoppm_exe: str,
    tmpdir: str,
    pdf_path: str,
    page_num: int,
    tag: str,
    accent: tuple[int, int, int],
    pill_text: str,
    title_text: str,
    out_filename: str,
    footer_note: str | None = None,
) -> str:
    page_img = render_pdf_page(pdftoppm_exe, pdf_path, page_num, 200, tmpdir, f"xhs_{tag}")
    W, H = 1200, 1600
    canvas = Image.new("RGB", (W, H), BG_XHS)
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W, 10], fill=accent)

    f_pill = load_font(22, bold=True)
    f_title = load_font(34, bold=True)

    # Header pill + title
    pw_txt = draw.textbbox((0, 0), pill_text, font=f_pill)[2] + 36
    px0 = 64
    draw.rounded_rectangle([px0, 36, px0 + pw_txt, 78], radius=21, fill=accent)
    draw.text((px0 + 18, 44), pill_text, font=f_pill, fill=(255, 255, 255))
    draw.text((px0 + pw_txt + 18, 38), title_text, font=f_title, fill=INK_DARK)

    bottom_reserved = 96 if footer_note else 36
    max_pw = W - 112
    max_ph = H - 104 - bottom_reserved
    tw, th = fit_size(page_img.size, max_pw, max_ph)
    tx = (W - tw) // 2
    ty = 104 + (max_ph - th) // 2
    paste_with_shadow(canvas, page_img, (tx, ty), (tw, th), shadow_offset=(0, 12), shadow_blur=20, shadow_alpha=60)

    if footer_note:
        f_foot = load_font(23, bold=True)
        bar_y0 = H - 78
        draw.rounded_rectangle([56, bar_y0, W - 56, H - 22], radius=12, fill=(255, 253, 249), outline=accent, width=2)
        draw_centered_text(draw, footer_note, W // 2, bar_y0 + 14, f_foot, accent)

    out_path = os.path.join(XHS_DIR, out_filename)
    canvas.save(out_path, format="PNG", optimize=True)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Build README preview assets and optional 9-pic promo posters.")
    parser.add_argument("--preview-only", action="store_true", help="Only build assets/preview/*.jpg without touching promo/xhs_9pics.")
    parser.add_argument("--en-only", action="store_true", help="Only build assets/preview/vol2_en_spreads.jpg.")
    args = parser.parse_args()

    os.makedirs(PREVIEW_DIR, exist_ok=True)
    if not args.preview_only and not args.en_only:
        os.makedirs(XHS_DIR, exist_ok=True)
    pdftoppm_exe = find_pdftoppm()

    generated: list[str] = []
    with tempfile.TemporaryDirectory(prefix="aixue_promo_") as tmpdir:
        if not args.en_only:
            generated.append(build_cover_showcase(pdftoppm_exe, tmpdir))
            generated.append(
                build_spread_grid(
                    pdftoppm_exe,
                    tmpdir,
                    VOL1_PDF,
                    "v1_grid",
                    [
                        (8, "绪言 · 2017–2026 模型演进树"),
                        (17, "第1章 · 《最后的晚餐》式 1+12 模型长卷"),
                        (25, "第2章 · 同一句“晚安”，五家说话指纹对比"),
                        (91, "附录一 · 九位 AI 少女形态图鉴"),
                    ],
                    "《AI学 · 必修第一册（上册）》内页精选：技术谱系、说话指纹与角色图鉴",
                    GOLD_ACCENT,
                    "vol1_spreads.jpg",
                )
            )
            generated.append(
                build_spread_grid(
                    pdftoppm_exe,
                    tmpdir,
                    VOL2_PDF,
                    "v2_grid",
                    [
                        (7, "绪言 · 上册现象与下册数学机制对照"),
                        (44, "第5章 · 迎合奖励反超与对齐税"),
                        (54, "第6章 · 定理 6.2 多数表决劣化定理"),
                        (75, "附录一 · 微定理与工程判据总表（全册共 20 条）"),
                    ],
                    "《AI学 · 必修第二册（下册）》内页精选：用高中数学算清 AI 边界",
                    BLUE_ACCENT,
                    "vol2_spreads.jpg",
                )
            )

        if os.path.exists(VOL2_EN_PDF):
            generated.append(
                build_spread_grid(
                    pdftoppm_exe,
                    tmpdir,
                    VOL2_EN_PDF,
                    "v2_en_grid",
                    [
                        (1, "Cover · Foundations of AI (Vol. 2 · 71 Pages)"),
                        (19, "Ch. 2 · Quadratic Prefill vs. Linear KV Cache"),
                        (48, "Ch. 6 · 3-Model Majority Voting Trap (p = 0.5)"),
                        (66, "Appendix A · Micro-Theorems Atlas (Part I)"),
                    ],
                    "Foundations of AI · Volume 2 (English Edition — Self-Contained)",
                    BLUE_ACCENT,
                    "vol2_en_spreads.jpg",
                )
            )

        if not args.preview_only and not args.en_only:
            # 9-pic social media pack
            generated.append(build_xhs_cover_poster(pdftoppm_exe, tmpdir))
            xhs_specs = [
                (VOL1_PDF, 91, "p2", GOLD_ACCENT, "上册 · 附录一", "九位 AI 向导：把技术特征画进角色细节", "02_上册九位向导图鉴.png", None),
                (VOL1_PDF, 17, "p3", GOLD_ACCENT, "上册 · 第 1 章", "一幅《最后的晚餐》式 1+12 模型生态长卷", "03_上册最后的晚餐长卷.png", None),
                (VOL1_PDF, 25, "p4", GOLD_ACCENT, "上册 · 第 2 章", "同样说一句“晚安”，五家模型说话有多不一样？", "04_同一句话五种回答.png", None),
                (VOL2_PDF, 7, "p5", BLUE_ACCENT, "下册 · 绪言", "为什么数错 strawberry？用高中数学算给你看", "05_上下册现象与数学对照.png", None),
                (VOL2_PDF, 44, "p6", BLUE_ACCENT, "下册 · 第 5 章", "模型为什么会顺着你胡说？推导“迎合反超定理”", "06_迎合奖励反超与对齐税.png", None),
                (VOL2_PDF, 54, "p7", BLUE_ACCENT, "下册 · 第 6 章", "三家模型投票，为什么有时候越投越错？", "07_三模型投票越投越错.png", None),
                (VOL2_PDF, 75, "p8", BLUE_ACCENT, "下册 · 附录一", "微定理速查总表（上篇10条 · 全册共20条）", "08_20条微定理速查总表.png", None),
                (VOL1_PDF, 97, "p9", GOLD_ACCENT, "全书 · 后记", "模型写出草稿，但提出问题与签字担责是人的事", "09_后记金句与开源获取.png", "GitHub 开源免费下载：aporiafox/AI-Xue（CC BY-NC-SA 4.0）"),
            ]
            for spec in xhs_specs:
                generated.append(build_xhs_single_page_card(pdftoppm_exe, tmpdir, *spec))

    print("=== Generated Promo Assets ===")
    for p in generated:
        with Image.open(p) as im:
            w, h = im.size
        kb = os.path.getsize(p) / 1024.0
        rel = os.path.relpath(p, ROOT)
        print(f"  {rel} | {w}x{h} | {kb:.1f} KB")


if __name__ == "__main__":
    main()
