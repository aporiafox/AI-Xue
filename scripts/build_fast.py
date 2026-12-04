# -*- coding: utf-8 -*-
"""
Fast dual-volume compiler: compiles vol1 & vol2 straight to the two main output PDFs
without copying redundant archives or rendering 140+ PNGs unless requested.
"""
import os
import shutil
import time
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "output")

TARGETS = [
    ("vol1/main.typ", "AI学_必修第一册_上册.pdf", "AI学_必修第一册_上册_最新极速版.pdf"),
    ("vol2/main.typ", "AI学_必修第二册_下册.pdf", "AI学_必修第二册_下册_最新极速版.pdf"),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t_total = time.time()
    for src_rel, main_name, fallback_name in TARGETS:
        t0 = time.time()
        pdf_bytes = typst.compile(os.path.join(ROOT, src_rel), root=ROOT)
        dt = time.time() - t0
        out_path = os.path.join(OUT_DIR, main_name)
        try:
            with open(out_path, "wb") as f:
                f.write(pdf_bytes)
            saved = main_name
        except PermissionError:
            fb_path = os.path.join(OUT_DIR, fallback_name)
            with open(fb_path, "wb") as f:
                f.write(pdf_bytes)
            saved = f"{fallback_name} (LOCKED: {main_name})"
        print(f"[OK] {saved} | {len(pdf_bytes)/1024/1024:.2f} MB | {dt:.2f}s")
    print(f"Total fast build time: {time.time() - t_total:.2f}s")


if __name__ == "__main__":
    main()
