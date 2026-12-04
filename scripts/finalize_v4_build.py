"""
Final surgical eyelet cleanup on CL_stamp_teen, KM_moonshot_teen, tea_party_duo,
and MEME_literal_squirrel_fish + dual-volume compile + artifact showcase export.
"""
import os
import shutil
import subprocess
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")
ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"


def clear_enclosed_neutral_eyelets(png_path: str, min_y_frac: float = 0.0, max_area_frac: float = 0.015):
    im = Image.open(png_path).convert("RGBA")
    rgba = np.array(im, dtype=np.float32)
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3] / 255.0
    h, w = alpha.shape

    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    # Candidate neutral bright interior components bounded by dark crayon ink
    cand = (alpha > 0.5) & (lum >= 225.0) & (chroma <= 9.0)
    vis = np.zeros((h, w), dtype=bool)
    cleared = np.zeros((h, w), dtype=bool)
    n_cleared = 0
    max_area = int(max_area_frac * h * w)

    ys_all, xs_all = np.where(cand)
    for sy, sx in zip(ys_all, xs_all):
        if vis[sy, sx]:
            continue
        q = deque([(sy, sx)])
        vis[sy, sx] = True
        py_list, px_list = [sy], [sx]
        while q:
            py, px = q.popleft()
            for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not vis[ny, nx]:
                    vis[ny, nx] = True
                    py_list.append(ny)
                    px_list.append(nx)
                    q.append((ny, nx))

        area = len(py_list)
        if area < 8 or area > max_area:
            continue
        py_arr = np.array(py_list)
        px_arr = np.array(px_list)
        if py_arr.min() < int(min_y_frac * h):
            continue
        p80_lum = float(np.percentile(lum[py_arr, px_arr], 80))
        p30_chr = float(np.percentile(chroma[py_arr, px_arr], 30))
        # Pure white background eyelet (even with JPEG edge bleed) has p80_lum >= 247 & center chroma <= 5.5
        if p80_lum >= 247.0 and p30_chr <= 5.5:
            cleared[py_arr, px_arr] = True
            n_cleared += 1

    if n_cleared > 0:
        # Also unmix 2px rim around cleared eyelets so zero white halo remains!
        rim_im = Image.fromarray(cleared.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
        rim = (np.array(rim_im) > 127) & (~cleared) & (alpha > 0.0) & (lum > 115.0) & (chroma <= 18.0)

        alpha[cleared] = 0.0
        rgb[cleared] = np.array([74.0, 59.0, 53.0], dtype=np.float32)

        new_a = np.clip((248.0 - lum) / (248.0 - 70.0), 0.0, 1.0)
        alpha = np.where(rim, np.minimum(alpha, np.power(new_a, 1.15)), alpha)
        rgb = np.where(rim[:, :, None], np.array([74.0, 59.0, 53.0], dtype=np.float32), rgb)

        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
        out[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
        Image.fromarray(out, mode="RGBA").save(png_path, optimize=True)

    print(f"[EYELET] {os.path.basename(png_path):30s} -> cleared {n_cleared} enclosed white eyelets")


def main():
    clear_enclosed_neutral_eyelets(os.path.join(SKETCH_DIR, "CL_stamp_teen.png"), min_y_frac=0.0, max_area_frac=0.008)
    clear_enclosed_neutral_eyelets(os.path.join(SKETCH_DIR, "CL_ban_stamp_gag.png"), min_y_frac=0.0, max_area_frac=0.008)
    clear_enclosed_neutral_eyelets(os.path.join(SKETCH_DIR, "KM_moonshot_teen.png"), min_y_frac=0.0, max_area_frac=0.005)
    clear_enclosed_neutral_eyelets(os.path.join(SKETCH_DIR, "tea_party_duo.png"), min_y_frac=0.45, max_area_frac=0.015)
    clear_enclosed_neutral_eyelets(os.path.join(SKETCH_DIR, "MEME_literal_squirrel_fish.png"), min_y_frac=0.65, max_area_frac=0.015)

    subprocess.run([sys.executable, "build.py", "--input", "vol1/main.typ", "--output", "output/AI学_必修第一册_上册.pdf", "--render-qa", "--qa-dir", "output/qa_pages"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "build.py", "--input", "vol2/main.typ", "--output", "output/AI学_必修第二册_下册.pdf", "--render-qa", "--qa-dir", "output/qa_pages_vol2"], cwd=ROOT, check=True)

    # Ensure paired _人教精装版.pdf exists for Vol 2 too
    v2_main = os.path.join(ROOT, "output", "AI学_必修第二册_下册.pdf")
    v2_paired = os.path.join(ROOT, "output", "AI学_必修第二册_下册_人教精装版.pdf")
    if os.path.exists(v2_main):
        shutil.copy2(v2_main, v2_paired)

    # Copy 8 showcase PNGs to ART_DIR for walkthrough.md
    showcase_copies = [
        (os.path.join(ROOT, "output", "qa_pages", "page_01.png"), "showcase_v4_vol1_cover.png"),
        (os.path.join(ROOT, "output", "qa_pages", "page_06.png"), "showcase_v4_vol1_toc.png"),
        (os.path.join(ROOT, "output", "qa_pages", "page_11.png"), "showcase_v4_vol1_ch1_claude.png"),
        (os.path.join(ROOT, "output", "qa_pages", "page_39.png"), "showcase_v4_vol1_server_busy.png"),
        (os.path.join(ROOT, "output", "qa_pages", "page_90.png"), "showcase_v4_vol1_vibe_coding.png"),
        (os.path.join(ROOT, "output", "qa_pages", "page_108.png"), "showcase_v4_vol1_atlas.png"),
        (os.path.join(ROOT, "output", "qa_pages_vol2", "page_01.png"), "showcase_v4_vol2_cover.png"),
        (os.path.join(ROOT, "output", "qa_pages_vol2", "page_05.png"), "showcase_v4_vol2_toc.png"),
        (os.path.join(ROOT, "output", "qa_pages_vol2", "page_63.png"), "showcase_v4_vol2_squirrel_dit.png"),
        (os.path.join(ROOT, "output", "qa_pages_vol2", "page_78.png"), "showcase_v4_vol2_atlas.png"),
    ]
    for src, dst in showcase_copies:
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(ART_DIR, dst))
            print(f"[SHOW] Copied {os.path.basename(src)} -> {dst}")


if __name__ == "__main__":
    main()
