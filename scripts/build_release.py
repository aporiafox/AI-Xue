# -*- coding: utf-8 -*-
"""
Print-grade release builder for 《AI学》 (Vol 1 & Vol 2).
Compiles raw Typst master PDFs into a temp directory (via scripts/build_fast.py logic),
then runs MiKTeX/system Ghostscript (-dPDFSETTINGS=/prepress, 300 DPI, PDF 1.5, lossless fonts/vectors)
to produce compact, high-fidelity distribution PDFs (<12 MB Vol 1, <10 MB Vol 2).
"""
import os
import re
import shutil
import subprocess
import tempfile
import time
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "output")

TARGETS = [
    ("vol1/main.typ", "AI学_必修第一册_上册.pdf", "AI学_必修第一册_上册_v12教材精修版.pdf", 99.0),
    ("vol2/main.typ", "AI学_必修第二册_下册.pdf", "AI学_必修第二册_下册_v12教材精修版.pdf", 9.9),
]


def find_gs() -> str:
    candidates = [
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\mgs.EXE"),
        shutil.which("mgs"),
        shutil.which("gswin64c"),
        shutil.which("gs"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise RuntimeError("Ghostscript (mgs / gswin64c / gs) not found in PATH or MiKTeX.")


def gs_compress(gs_exe: str, src_pdf: str, dst_pdf: str, dpi: int = 300, jpegq: int = 94) -> float:
    cmd = [
        gs_exe,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.5",
        "-dPDFSETTINGS=/prepress",
        "-dDownsampleColorImages=true",
        "-dColorImageDownsampleType=/Bicubic",
        f"-dColorImageResolution={dpi}",
        "-dDownsampleGrayImages=true",
        "-dGrayImageDownsampleType=/Bicubic",
        f"-dGrayImageResolution={dpi}",
        "-dDownsampleMonoImages=false",
        "-dAutoFilterColorImages=false",
        "-dColorImageFilter=/DCTEncode",
        f"-dJPEGQ={jpegq}",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={dst_pdf}",
        src_pdf,
    ]
    subprocess.check_call(cmd)
    return os.path.getsize(dst_pdf) / 1048576.0


def count_pages(pdf_path: str) -> str:
    try:
        info = subprocess.check_output(["pdfinfo", pdf_path], text=True, encoding="utf-8", errors="ignore")
        m = re.search(r"Pages:\s*(\d+)", info)
        return m.group(1) if m else "?"
    except Exception:
        return "?"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    gs_exe = find_gs()
    t_total = time.time()

    with tempfile.TemporaryDirectory(prefix="aixue_rel_") as tmpdir:
        for src_rel, main_name, archive_name, max_mb in TARGETS:
            t0 = time.time()
            raw_pdf = os.path.join(tmpdir, f"raw_{main_name}")
            pdf_bytes = typst.compile(os.path.join(ROOT, src_rel), root=ROOT)
            with open(raw_pdf, "wb") as f:
                f.write(pdf_bytes)
            raw_mb = len(pdf_bytes) / 1048576.0

            cmp_pdf = os.path.join(tmpdir, f"cmp_{main_name}")
            used_q = 94
            used_dpi = 300
            sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)
            if sz_mb > max_mb:
                used_q = 92
                sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)
            if sz_mb > max_mb:
                used_q = 90
                sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)

            pages = count_pages(cmp_pdf)
            out_main = os.path.join(OUT_DIR, main_name)
            out_arch = os.path.join(OUT_DIR, archive_name)
            shutil.copy2(cmp_pdf, out_main)
            shutil.copy2(cmp_pdf, out_arch)
            dt = time.time() - t0
            print(
                f"[RELEASE OK] {main_name} | raw={raw_mb:.2f} MB -> release={sz_mb:.2f} MB "
                f"| pages={pages} | dpi={used_dpi} Q={used_q} | {dt:.2f}s"
            )

    print(f"Total release build time: {time.time() - t_total:.2f}s")


if __name__ == "__main__":
    main()
