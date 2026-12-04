"""
《AI学》教材一键编译与页面快照质检脚本
用法:
  python build.py                  # 编译必修第一册样章 PDF 并输出页数与尺寸校验
  python build.py --render-qa      # 额外将每页渲染为低开销 PNG 快照供版式复核
"""
import argparse
import os
import sys
import time
import typst
import pypdfium2 as pdfium

ROOT = os.path.dirname(os.path.abspath(__file__))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=os.path.join(ROOT, "vol1", "main.typ"))
    parser.add_argument("--output", default=os.path.join(ROOT, "output", "AI学_必修第一册_样章打样.pdf"))
    parser.add_argument("--render-qa", action="store_true")
    parser.add_argument("--qa-dir", default=os.path.join(ROOT, "output", "qa_pages"))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    t0 = time.perf_counter()
    pdf_bytes = typst.compile(args.input, root=ROOT)
    actual_out = None
    base, ext = os.path.splitext(args.output)
    candidates = [
        args.output,
        f"{base}_人教精装版{ext}",
        f"{base}_v5精修定稿版{ext}",
    ]
    for cand in candidates:
        try:
            with open(cand, "wb") as f:
                f.write(pdf_bytes)
            actual_out = cand
            if cand != args.output:
                print(f"[WARN] Primary PDF locked in viewer; saved new build -> {actual_out}")
            break
        except OSError:
            continue
    if actual_out is None:
        actual_out = f"{base}_v5_{int(time.time())}{ext}"
        with open(actual_out, "wb") as f:
            f.write(pdf_bytes)
    dt = time.perf_counter() - t0

    doc = pdfium.PdfDocument(actual_out)
    n_pages = len(doc)
    size_kb = os.path.getsize(actual_out) / 1024.0
    print(f"[OK] Compiled -> {actual_out}")
    print(f"     Pages: {n_pages} | Size: {size_kb:.1f} KB | Elapsed: {dt:.2f}s")

    if args.render_qa:
        if os.path.exists(args.qa_dir):
            for f in os.listdir(args.qa_dir):
                if f.endswith(".png"):
                    os.remove(os.path.join(args.qa_dir, f))
        os.makedirs(args.qa_dir, exist_ok=True)
        for idx in range(n_pages):
            page = doc[idx]
            bmp = page.render(scale=1.5)
            pil_img = bmp.to_pil()
            out_png = os.path.join(args.qa_dir, f"page_{idx+1:02d}.png")
            pil_img.save(out_png)
        print(f"[QA] Rendered {n_pages} page snapshots -> {args.qa_dir}")

if __name__ == "__main__":
    main()
