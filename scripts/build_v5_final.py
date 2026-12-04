"""
Official v5.0 Dual-Volume Compilation & Fresh QA Page Rendering.
Writes both main PDF paths (or _人教精装版 fallback if open in viewer) and renders fresh
180-DPI PNG pages into output/qa_pages_v5 and output/qa_pages_vol2_v5.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    qa1 = os.path.join(ROOT, "output", "qa_pages_v5")
    qa2 = os.path.join(ROOT, "output", "qa_pages_vol2_v5")
    os.makedirs(qa1, exist_ok=True)
    os.makedirs(qa2, exist_ok=True)

    print("=== Compiling Volume 1 (必修第一册 · v5.0) ===")
    subprocess.run(
        [
            sys.executable, "build.py",
            "--input", "vol1/main.typ",
            "--output", "output/AI学_必修第一册_上册.pdf",
            "--render-qa", "--qa-dir", "output/qa_pages_v5",
        ],
        cwd=ROOT,
        check=True,
    )

    print("=== Compiling Volume 2 (必修第二册 · v5.0) ===")
    subprocess.run(
        [
            sys.executable, "build.py",
            "--input", "vol2/main.typ",
            "--output", "output/AI学_必修第二册_下册.pdf",
            "--render-qa", "--qa-dir", "output/qa_pages_vol2_v5",
        ],
        cwd=ROOT,
        check=True,
    )

    # Sync paired _v5精修定稿版.pdf copies for both volumes so user has a clean pair!
    for stem in ("AI学_必修第一册_上册", "AI学_必修第二册_下册"):
        v5_pdf = os.path.join(ROOT, "output", f"{stem}_v5精修定稿版.pdf")
        main_pdf = os.path.join(ROOT, "output", f"{stem}.pdf")
        if os.path.exists(main_pdf) and (not os.path.exists(v5_pdf) or os.path.getmtime(main_pdf) > os.path.getmtime(v5_pdf)):
            try:
                shutil.copy2(main_pdf, v5_pdf)
                print(f"[SYNC] Paired {stem}_v5精修定稿版.pdf")
            except OSError:
                pass

    n1 = len([f for f in os.listdir(qa1) if f.endswith(".png")])
    n2 = len([f for f in os.listdir(qa2) if f.endswith(".png")])
    print(f"[DONE] Vol 1 rendered {n1} pages -> {qa1}")
    print(f"[DONE] Vol 2 rendered {n2} pages -> {qa2}")


if __name__ == "__main__":
    main()
