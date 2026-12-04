# -*- coding: utf-8 -*-
"""
Official v11.0 Dual-Volume Compilation, Clean Folder Rendering & Breathable Spacing Whitespace Audit Script.
Renders into output/qa_pages_v11_vol1 and output/qa_pages_v11_vol2, removing any stale trailing page_*.png files.
"""
import glob
import os
import re
import time
import numpy as np
from PIL import Image
import pypdfium2 as pdfium
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def detect_2d_side_holes(im_l: np.ndarray, page_h_mm: float = 297.0):
    """Detect tall (>=48mm) one-sided vertical blank voids caused by imbalanced columns."""
    h, w = im_l.shape
    y0, y1 = int(h * 0.085), int(h * 0.915)
    body_h_mm = page_h_mm * (0.915 - 0.085)
    mm_per_px = body_h_mm / (y1 - y0)

    # Compare left (12%..56%) vs right (60%..88%)
    left_band = im_l[y0:y1, int(w * 0.12):int(w * 0.56)]
    right_band = im_l[y0:y1, int(w * 0.60):int(w * 0.88)]
    step = max(8, int(round(3.0 / mm_per_px)))
    holes = []
    for label, active_side, empty_side in [
        ("RIGHT_SIDEBAR_HOLE", left_band, right_band),
        ("LEFT_MAIN_HOLE", right_band, left_band),
    ]:
        n_bins = (y1 - y0) // step
        act = np.array([(active_side[i * step:(i + 1) * step] < 242).mean() > 0.015 for i in range(n_bins)])
        emp = np.array([(empty_side[i * step:(i + 1) * step] < 242).mean() < 0.004 for i in range(n_bins)])
        both = act & emp
        best = 0
        cur = 0
        best_pos = 0.0
        for idx, val in enumerate(both):
            if val:
                cur += 1
                if cur > best:
                    best = cur
                    best_pos = (idx - cur + 1) * step * mm_per_px + page_h_mm * 0.085
            else:
                cur = 0
        hole_mm = best * step * mm_per_px
        if hole_mm >= 48.0:
            holes.append((label, round(hole_mm, 1), round(best_pos, 1)))
    return holes


def detect_internal_vertical_gaps(ink_rows: np.ndarray, page_h_mm: float = 297.0, min_gap_mm: float = 18.0):
    """Detect internal horizontal-band vertical gaps (>=18.0mm) between top-most and bottom-most ink rows."""
    nz = np.where(ink_rows)[0]
    if len(nz) < 2:
        return []
    body_h_mm = page_h_mm * (0.915 - 0.085)
    mm_per_px = body_h_mm / len(ink_rows)
    first_ink, last_ink = int(nz[0]), int(nz[-1])
    gaps = []
    cur = 0
    start_idx = first_ink
    for idx in range(first_ink, last_ink + 1):
        if not ink_rows[idx]:
            if cur == 0:
                start_idx = idx
            cur += 1
        else:
            if cur > 0:
                gap_mm = cur * mm_per_px
                if gap_mm >= min_gap_mm:
                    y_mm = page_h_mm * 0.085 + start_idx * mm_per_px
                    gaps.append((round(float(gap_mm), 1), round(float(y_mm), 1)))
                cur = 0
    return gaps


def classify_page_role(pno: int, n_pages: int, page_texts: list[str]) -> str:
    """Classify page role (CIP p.03, chapter/section-end, or mid-section) for whitespace reporting."""
    cur_txt = page_texts[pno - 1]
    if pno == 3 and ("图书在版编目" in cur_txt or "CIP" in cur_txt):
        return "CIP_p03"
    if pno == n_pages:
        return "CHAPTER_OR_SECTION_END"
    next_lines = [ln.strip() for ln in page_texts[pno].splitlines() if ln.strip()]
    if next_lines and next_lines[0].startswith("普通高中教科书"):
        next_lines = next_lines[1:]
    head = " ".join(next_lines[:4])[:60]
    if (
        re.match(r"^第\s*[0-9一二三四五六七八九十]+\s*章", head)
        or head.startswith("附录")
        or head.startswith("谱 附录")
        or head.startswith("后记")
        or head.startswith("致同学们")
        or head.startswith("目")
        or "问题探讨" in head
        or (len(next_lines) > 1 and re.match(r"^第\s*[0-9一二三四五六七八九十]+\s*章", next_lines[1]))
    ):
        return "CHAPTER_OR_SECTION_END"
    cur_head = cur_txt.lstrip()[:48].replace("\r", " ").replace("\n", " ")
    if cur_head.startswith("目") or cur_head.startswith("致同学们") or cur_head.startswith("后记"):
        return "CHAPTER_OR_SECTION_END"
    return "MID_SECTION"


def compile_and_render(typ_rel: str, stem: str, qa_subdir: str):
    t0 = time.perf_counter()
    inp = os.path.join(ROOT, typ_rel)
    pdf_bytes = typst.compile(inp, root=ROOT)
    dt = time.perf_counter() - t0

    out_dir = os.path.join(ROOT, "output")
    os.makedirs(out_dir, exist_ok=True)
    targets = [
        os.path.join(out_dir, f"{stem}.pdf"),
        os.path.join(out_dir, f"{stem}_v11全书重写精修版.pdf"),
        os.path.join(out_dir, f"{stem}_v10宽松舒适定稿版.pdf"),
        os.path.join(out_dir, f"{stem}_v9全模型联审定稿版.pdf"),
        os.path.join(out_dir, f"{stem}_v8精修定稿版.pdf"),
        os.path.join(out_dir, f"{stem}_v7全Q版精修版.pdf"),
        os.path.join(out_dir, f"{stem}_v6终极精修版.pdf"),
        os.path.join(out_dir, f"{stem}_v5精修定稿版.pdf"),
        os.path.join(out_dir, f"{stem}_人教精装版.pdf"),
    ]
    saved_paths = []
    for tgt in targets:
        try:
            with open(tgt, "wb") as f:
                f.write(pdf_bytes)
            saved_paths.append(tgt)
        except OSError as e:
            print(f"[LOCKED] Skipped {os.path.basename(tgt)} ({e})")

    if not saved_paths:
        fallback = os.path.join(out_dir, f"{stem}_v11_{int(time.time())}.pdf")
        with open(fallback, "wb") as f:
            f.write(pdf_bytes)
        saved_paths.append(fallback)

    doc = pdfium.PdfDocument(saved_paths[-1])
    n_pages = len(doc)
    qa_dir = os.path.join(out_dir, qa_subdir)
    os.makedirs(qa_dir, exist_ok=True)
    # Clean stale PNGs from previous runs so no extra trailing pages remain
    for old_png in glob.glob(os.path.join(qa_dir, "page_*.png")):
        try:
            os.remove(old_png)
        except OSError:
            pass

    rendered = []
    page_snippets = []
    page_texts = []
    toc_missing = []
    forbidden_hits = []
    v11_prose_hits = []
    backtick_hits = []
    unresolved_ref_hits = []
    forbidden_terms = [
        "称谓辨析",
        "切勿混称",
        "Your account has been disabled",
        "GPT-6",
        "Sol / Luna",
        "K2.5",
        "arXiv:2305.15448",
        "100 路 Agent Swarm",
        "2026 V4",
    ]
    v11_prose_terms = [
        "值得注意的是",
        "综上所述",
        "这标志着",
        "赋能",
        "全方位",
        "无缝",
        "穿透表象",
        "认知闭环",
        "全链路",
    ]
    for idx in range(n_pages):
        pg = doc[idx]
        bmp = pg.render(scale=1.5)
        out_png = os.path.join(qa_dir, f"page_{idx + 1:02d}.png")
        bmp.to_pil().save(out_png)
        rendered.append(out_png)
        raw_txt = pg.get_textpage().get_text_bounded().strip()
        page_texts.append(raw_txt)
        txt = raw_txt.replace("\r", " ").replace("\n", " ")
        page_snippets.append((len(txt), txt[:64]))
        if (idx + 1) in (4, 5, 6, 7, 8) and "……" not in txt and "—" in raw_txt and ("目" in raw_txt or "第" in raw_txt):
            for ln in raw_txt.splitlines():
                if ln.strip().endswith("—"):
                    toc_missing.append((idx + 1, ln.strip()))
        for ft in forbidden_terms:
            if ft in raw_txt:
                forbidden_hits.append((idx + 1, ft))
        for vt in v11_prose_terms:
            if vt in raw_txt:
                v11_prose_hits.append((idx + 1, vt))
        if "`" in raw_txt:
            for ln in raw_txt.splitlines():
                if "`" in ln:
                    backtick_hits.append((idx + 1, ln.strip()[:60]))
        if "??" in raw_txt or "label <" in raw_txt:
            for ln in raw_txt.splitlines():
                if "??" in ln or "label <" in ln:
                    unresolved_ref_hits.append((idx + 1, ln.strip()[:60]))
    doc.close()

    bot_gaps = []
    all_bot_p3 = []
    blank_ge_46 = []
    end_ge_60 = []
    internal_gaps_list = []
    holes_2d = []
    for pg_idx, fpath in enumerate(rendered, 1):
        im = np.array(Image.open(fpath).convert("L"))
        h, w = im.shape
        body = im[int(h * 0.085):int(h * 0.915), int(w * 0.10):int(w * 0.90)]
        ink_rows = (body < 242).mean(axis=1) > 0.008
        nz = np.where(ink_rows)[0]
        bot_empty = 1.0 - (nz[-1] / len(ink_rows)) if len(nz) else 1.0
        bot_gaps.append(bot_empty)
        if pg_idx >= 3:
            all_bot_p3.append((pg_idx, round(float(bot_empty), 2)))
            role = classify_page_role(pg_idx, n_pages, page_texts)
            if bot_empty >= 0.46:
                blank_ge_46.append((pg_idx, round(float(bot_empty), 2), role))
            if role == "CHAPTER_OR_SECTION_END" and bot_empty >= 0.60:
                end_ge_60.append((pg_idx, round(float(bot_empty), 2), role))
            ig = detect_internal_vertical_gaps(ink_rows)
            if ig:
                internal_gaps_list.append((pg_idx, ig))
        if pg_idx >= 7:
            h2 = detect_2d_side_holes(im)
            if h2:
                holes_2d.append((pg_idx, h2))

    print(f"[{stem}] Pages={n_pages} | Size={len(pdf_bytes)/1024/1024:.2f} MB | Compile={dt:.2f}s")
    print(f"  Saved -> {[os.path.basename(p) for p in saved_paths]}")
    print(f"  Avg bottom blank (p3+)={np.mean(bot_gaps[2:]):.2f} | (p7+)={np.mean(bot_gaps[6:]):.2f}")
    print(f"  Bottom blank all pages (p3+): {all_bot_p3}")
    print(f"  bot_empty >= 0.46 (count={len(blank_ge_46)}):")
    for pno, bg, role in blank_ge_46:
        clen, snip = page_snippets[pno - 1]
        print(f"    p.{pno:02d} [{role}] (bot_empty={bg:.2f}, chars={clen}): {snip}")
    print(f"  Chapter/section-end bot_empty >= 0.60 (count={len(end_ge_60)}):")
    for pno, bg, role in end_ge_60:
        clen, snip = page_snippets[pno - 1]
        print(f"    p.{pno:02d} [{role}] (bot_empty={bg:.2f}, chars={clen}): {snip}")
    print(f"  Internal vertical gaps (>=18.0mm, p3+): {internal_gaps_list}")
    print(f"  2D Side Holes (>=48.0mm, p7+): {holes_2d}")
    print(
        f"  TOC unresolved='—': {toc_missing} | Unresolved refs: {unresolved_ref_hits} "
        f"| Forbidden term hits: {forbidden_hits} | v11 prose hits: {v11_prose_hits} | Literal backticks: {backtick_hits}"
    )
    return n_pages


def main():
    compile_and_render("vol1/main.typ", "AI学_必修第一册_上册", "qa_pages_v11_vol1")
    compile_and_render("vol2/main.typ", "AI学_必修第二册_下册", "qa_pages_v11_vol2")


if __name__ == "__main__":
    main()
