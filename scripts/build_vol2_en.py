# -*- coding: utf-8 -*-
"""
Print-grade release builder for AI-Xue Volume 2 (English Edition).
Compiles vol2_en/main.typ via Typst and runs Ghostscript (-dPDFSETTINGS=/prepress, 300 DPI)
to produce compact output/AI-Xue-Vol2-EN.pdf (< 9.9 MB).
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

SRC_REL = "vol2_en/main.typ"
OUT_NAME = "AI-Xue-Vol2-EN.pdf"
MAX_MB = 9.9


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
        try:
            import pypdfium2 as pdfium
            doc = pdfium.PdfDocument(pdf_path)
            n = len(doc)
            doc.close()
            return str(n)
        except Exception:
            return "?"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    gs_exe = find_gs()
    t0 = time.time()

    with tempfile.TemporaryDirectory(prefix="aixue_vol2_en_") as tmpdir:
        raw_pdf = os.path.join(tmpdir, f"raw_{OUT_NAME}")
        pdf_bytes = typst.compile(os.path.join(ROOT, SRC_REL), root=ROOT)
        with open(raw_pdf, "wb") as f:
            f.write(pdf_bytes)
        raw_mb = len(pdf_bytes) / 1048576.0

        cmp_pdf = os.path.join(tmpdir, f"cmp_{OUT_NAME}")
        used_q = 94
        used_dpi = 300
        sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)
        if sz_mb > MAX_MB:
            used_q = 92
            sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)
        if sz_mb > MAX_MB:
            used_q = 90
            sz_mb = gs_compress(gs_exe, raw_pdf, cmp_pdf, dpi=used_dpi, jpegq=used_q)

        pages = count_pages(cmp_pdf)
        out_path = os.path.join(OUT_DIR, OUT_NAME)
        shutil.copy2(cmp_pdf, out_path)
        dt = time.time() - t0
        print(
            f"[RELEASE OK] {OUT_NAME} | raw={raw_mb:.2f} MB -> release={sz_mb:.2f} MB "
            f"| pages={pages} | dpi={used_dpi} Q={used_q} | {dt:.2f}s"
        )


if __name__ == "__main__":
    main()
