# -*- coding: utf-8 -*-
"""
Official v6.0 Dual-Volume Compilation, QA Rendering & Whitespace Audit Script.
"""
import glob
import os
import time
import numpy as np
from PIL import Image
import pypdfium2 as pdfium
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def compile_and_render(typ_rel: str, stem: str, qa_subdir: str):
    t0 = time.perf_counter()
    inp = os.path.join(ROOT, typ_rel)
    pdf_bytes = typst.compile(inp, root=ROOT)
    dt = time.perf_counter() - t0

    out_dir = os.path.join(ROOT, "output")
    os.makedirs(out_dir, exist_ok=True)
    targets = [
        os.path.join(out_dir, f"{stem}.pdf"),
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
        fallback = os.path.join(out_dir, f"{stem}_v6_{int(time.time())}.pdf")
        with open(fallback, "wb") as f:
            f.write(pdf_bytes)
        saved_paths.append(fallback)

    doc = pdfium.PdfDocument(saved_paths[-1])
    n_pages = len(doc)
    qa_dir = os.path.join(out_dir, qa_subdir)
    os.makedirs(qa_dir, exist_ok=True)
    # Overwrite/render 1..n_pages and ignore any leftover higher-numbered PNGs in reporting
    rendered = []
    page_snippets = []
    for idx in range(n_pages):
        pg = doc[idx]
        bmp = pg.render(scale=1.5)
        out_png = os.path.join(qa_dir, f"page_{idx + 1:02d}.png")
        bmp.to_pil().save(out_png)
        rendered.append(out_png)
        txt = pg.get_textpage().get_text_bounded().strip().replace("\r", " ").replace("\n", " ")
        page_snippets.append((len(txt), txt[:58]))
    doc.close()

    # Quantitative whitespace scan
    bot_gaps = []
    sparse_50 = []
    sparse_35 = []
    for pg_idx, fpath in enumerate(rendered, 1):
        im = np.array(Image.open(fpath).convert("L"))
        h, w = im.shape
        body = im[int(h * 0.085):int(h * 0.915), int(w * 0.10):int(w * 0.90)]
        ink_rows = (body < 242).mean(axis=1) > 0.008
        nz = np.where(ink_rows)[0]
        bot_empty = 1.0 - (nz[-1] / len(ink_rows)) if len(nz) else 1.0
        bot_gaps.append(bot_empty)
        if pg_idx >= 7:  # skip frontmatter cover/title/CIP/TOC
            if bot_empty > 0.50:
                sparse_50.append((pg_idx, round(bot_empty, 2)))
            elif bot_empty > 0.35:
                sparse_35.append((pg_idx, round(bot_empty, 2)))

    print(f"[{stem}] Pages={n_pages} | Size={len(pdf_bytes)/1024/1024:.2f} MB | Compile={dt:.2f}s")
    print(f"  Saved -> {[os.path.basename(p) for p in saved_paths]}")
    print(f"  Avg bottom blank={np.mean(bot_gaps[6:]):.2f} | >50% blank pages={len(sparse_50)}: {sparse_50}")
    for pno, bg in sparse_50:
        clen, snip = page_snippets[pno - 1]
        print(f"    p.{pno:02d} (blank={bg:.2f}, chars={clen}): {snip}")
    print(f"  35%..50% blank pages={len(sparse_35)}: {sparse_35}")
    return n_pages


def main():
    compile_and_render("vol1/main.typ", "AI学_必修第一册_上册", "qa_pages_v6")
    compile_and_render("vol2/main.typ", "AI学_必修第二册_下册", "qa_pages_vol2_v6")


if __name__ == "__main__":
    main()
