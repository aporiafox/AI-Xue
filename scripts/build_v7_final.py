# -*- coding: utf-8 -*-
"""
Official v7.0 Dual-Volume Compilation, Clean Folder Rendering & 2D Whitespace/Hole Audit Script.
Renders exclusively into output/qa_pages_v7_vol1 and output/qa_pages_v7_vol2 without deleting older files.
"""
import os
import time
import numpy as np
from PIL import Image
import pypdfium2 as pdfium
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def detect_2d_side_holes(im_l: np.ndarray, page_h_mm: float = 297.0):
    """Detect tall (>48mm) one-sided vertical blank voids caused by imbalanced columns."""
    h, w = im_l.shape
    y0, y1 = int(h * 0.085), int(h * 0.915)
    body_h_mm = page_h_mm * (0.915 - 0.085)
    mm_per_px = body_h_mm / (y1 - y0)

    # Compare left (12%..56%) vs right (60%..88%)
    left_band = im_l[y0:y1, int(w * 0.12):int(w * 0.56)]
    right_band = im_l[y0:y1, int(w * 0.60):int(w * 0.88)]
    # Smooth vertically in 12px bins (~2.4mm) so normal line gaps don't fragment
    step = max(8, int(round(3.0 / mm_per_px)))
    holes = []
    for label, active_side, empty_side in [
        ("RIGHT_SIDEBAR_HOLE", left_band, right_band),
        ("LEFT_MAIN_HOLE", right_band, left_band),
    ]:
        # Downsample into vertical bins
        n_bins = (y1 - y0) // step
        act = np.array([(active_side[i * step:(i + 1) * step] < 242).mean() > 0.015 for i in range(n_bins)])
        emp = np.array([(empty_side[i * step:(i + 1) * step] < 242).mean() < 0.004 for i in range(n_bins)])
        both = act & emp
        # Find longest contiguous run where active side has content & other side is blank
        best = 0
        cur = 0
        best_pos = 0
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


def compile_and_render(typ_rel: str, stem: str, qa_subdir: str):
    t0 = time.perf_counter()
    inp = os.path.join(ROOT, typ_rel)
    pdf_bytes = typst.compile(inp, root=ROOT)
    dt = time.perf_counter() - t0

    out_dir = os.path.join(ROOT, "output")
    os.makedirs(out_dir, exist_ok=True)
    targets = [
        os.path.join(out_dir, f"{stem}.pdf"),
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
        fallback = os.path.join(out_dir, f"{stem}_v7_{int(time.time())}.pdf")
        with open(fallback, "wb") as f:
            f.write(pdf_bytes)
        saved_paths.append(fallback)

    doc = pdfium.PdfDocument(saved_paths[-1])
    n_pages = len(doc)
    qa_dir = os.path.join(out_dir, qa_subdir)
    os.makedirs(qa_dir, exist_ok=True)

    rendered = []
    page_snippets = []
    toc_missing = []
    forbidden_hits = []
    forbidden_terms = ["称谓辨析", "切勿混称", "Your account has been disabled", "GPT-6"]
    for idx in range(n_pages):
        pg = doc[idx]
        bmp = pg.render(scale=1.5)
        out_png = os.path.join(qa_dir, f"page_{idx + 1:02d}.png")
        bmp.to_pil().save(out_png)
        rendered.append(out_png)
        raw_txt = pg.get_textpage().get_text_bounded().strip()
        txt = raw_txt.replace("\r", " ").replace("\n", " ")
        page_snippets.append((len(txt), txt[:64]))
        if (idx + 1) in (5, 6, 7) and "……" not in txt and "—" in raw_txt and ("目" in raw_txt or "第" in raw_txt):
            # check dangling em-dash only at end of TOC lines
            for ln in raw_txt.splitlines():
                if ln.strip().endswith("—"):
                    toc_missing.append((idx + 1, ln.strip()))
        for ft in forbidden_terms:
            if ft in raw_txt:
                forbidden_hits.append((idx + 1, ft))
    doc.close()

    bot_gaps = []
    sparse_40 = []
    sparse_30 = []
    holes_2d = []
    for pg_idx, fpath in enumerate(rendered, 1):
        im = np.array(Image.open(fpath).convert("L"))
        h, w = im.shape
        body = im[int(h * 0.085):int(h * 0.915), int(w * 0.10):int(w * 0.90)]
        ink_rows = (body < 242).mean(axis=1) > 0.008
        nz = np.where(ink_rows)[0]
        bot_empty = 1.0 - (nz[-1] / len(ink_rows)) if len(nz) else 1.0
        bot_gaps.append(bot_empty)
        if pg_idx >= 7:
            if bot_empty > 0.40:
                sparse_40.append((pg_idx, round(float(bot_empty), 2)))
            elif bot_empty > 0.30:
                sparse_30.append((pg_idx, round(float(bot_empty), 2)))
            h2 = detect_2d_side_holes(im)
            if h2:
                holes_2d.append((pg_idx, h2))

    print(f"[{stem}] Pages={n_pages} | Size={len(pdf_bytes)/1024/1024:.2f} MB | Compile={dt:.2f}s")
    print(f"  Saved -> {[os.path.basename(p) for p in saved_paths]}")
    print(f"  Avg bottom blank (p7+)={np.mean(bot_gaps[6:]):.2f} | >40% blank={len(sparse_40)}: {sparse_40}")
    for pno, bg in sparse_40:
        clen, snip = page_snippets[pno - 1]
        print(f"    p.{pno:02d} (blank={bg:.2f}, chars={clen}): {snip}")
    print(f"  30%..40% blank={len(sparse_30)}: {sparse_30}")
    print(f"  2D Side Holes (>=48mm): {holes_2d}")
    print(f"  TOC unresolved='—': {toc_missing} | Forbidden term hits: {forbidden_hits}")
    return n_pages


def main():
    compile_and_render("vol1/main.typ", "AI学_必修第一册_上册", "qa_pages_v7_vol1")
    compile_and_render("vol2/main.typ", "AI学_必修第二册_下册", "qa_pages_v7_vol2")


if __name__ == "__main__":
    main()
