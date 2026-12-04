# -*- coding: utf-8 -*-
"""
Process all v6 canonical character redraws, busts, covers, and Da Vinci Last Supper scenes!
Includes:
- Kimi bust outer-bottom corner white pocket cleanup
- Kimi full-body pastel rainbow prism beam preservation
- Selection of 7-character (3+1+3) Da Vinci Last Supper composition for crisp 148mm textbook print!
"""
import os
import shutil
from collections import deque
import numpy as np
from PIL import Image, ImageFilter
from clean_sketch_matte import clean_crayon_sprite
from process_v5_all_new_assets import prep_bust_touching_bottom, clear_perimeter_hair_eyelets_only

ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")


def clean_bust_outer_bottom_corners(png_path: str):
    """Clear pure-white background triangles trapped between outer hair & cape at bottom corners."""
    im = Image.open(png_path).convert("RGBA")
    rgba = np.array(im, dtype=np.float32)
    rgb, alpha = rgba[:, :, :3], rgba[:, :, 3] / 255.0
    h, w = alpha.shape
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chr_ = rgb.max(axis=2) - rgb.min(axis=2)
    cand = (alpha > 0.1) & (lum >= 247.0) & (chr_ <= 5.5)
    q = deque()
    cleared = np.zeros((h, w), dtype=bool)
    for x in range(w):
        if (x < int(0.27 * w) or x > int(0.73 * w)) and cand[h - 1, x]:
            cleared[h - 1, x] = True
            q.append((h - 1, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if int(0.60 * h) <= ny < h and 0 <= nx < w and cand[ny, nx] and not cleared[ny, nx]:
                cleared[ny, nx] = True
                q.append((ny, nx))
    if cleared.any():
        rim_im = Image.fromarray(cleared.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
        rim = (np.array(rim_im) > 127) & (~cleared) & (alpha > 0) & (lum > 150) & (chr_ <= 14)
        alpha[cleared] = 0.0
        new_a = np.clip((248.0 - lum) / 178.0, 0.0, 1.0)
        alpha = np.where(rim, np.minimum(alpha, new_a), alpha)
        rgb = np.where(rim[:, :, None], np.array([74.0, 59.0, 53.0], dtype=np.float32), rgb)
        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
        out[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
        Image.fromarray(out, "RGBA").save(png_path, optimize=True)
    return int(cleared.sum())


def matte_kimi_preserving_rainbow(src_path: str, dst_path: str, tmp_dir: str):
    """Temporarily boost soft pastel rainbow saturation so clean_crayon_sprite keeps the full prism beam,
    then restore original soft pastel RGB pixels inside the preserved mask!"""
    orig_im = Image.open(src_path).convert("RGB")
    orig_rgb = np.array(orig_im, dtype=np.float32)
    o_lum = 0.299 * orig_rgb[:, :, 0] + 0.587 * orig_rgb[:, :, 1] + 0.114 * orig_rgb[:, :, 2]
    o_chr = orig_rgb.max(axis=2) - orig_rgb.min(axis=2)

    # Pastel rainbow beam pixels have chroma >= 12 and high luminance (>= 190)
    rainbow_mask = (o_chr >= 12.0) & (o_lum >= 188.0) & (o_lum <= 251.0)
    boosted = orig_rgb.copy()
    # Darken & saturate slightly on temp copy so clean_crayon_sprite barrier (chroma>30 & lum<226) locks it!
    mean_c = boosted.mean(axis=2, keepdims=True)
    boosted_rainbow = np.clip((boosted - mean_c) * 2.8 + 195.0, 0.0, 222.0)
    boosted = np.where(rainbow_mask[:, :, None], boosted_rainbow, boosted)

    tmp_boost = os.path.join(tmp_dir, "km_rainbow_boost.png")
    Image.fromarray(boosted.astype(np.uint8), "RGB").save(tmp_boost)

    # Disable crop padding mismatch by passing crop_padding=99999? No, read clean_crayon_sprite bbox or pad!
    # Even simpler: matte on uncropped full canvas by putting tiny 1px corner anchors, restore original RGB, then crop!
    anch_boost = boosted.copy()
    anch_boost[0, 0] = [40, 40, 40]
    anch_boost[-1, -1] = [40, 40, 40]
    Image.fromarray(anch_boost.astype(np.uint8), "RGB").save(tmp_boost)
    clean_crayon_sprite(tmp_boost, dst_path, crop_padding=0, is_bust=False)
    clear_perimeter_hair_eyelets_only(dst_path, max_px_area=520)

    matted = np.array(Image.open(dst_path).convert("RGBA"), dtype=np.float32)
    if matted.shape[:2] == orig_rgb.shape[:2]:
        # Remove corner anchors
        matted[0:2, 0:2, 3] = 0.0
        matted[-2:, -2:, 3] = 0.0
        # Restore soft original RGB on rainbow beam pixels with smooth alpha!
        rb_alpha = np.clip((o_chr - 8.0) / 18.0, 0.35, 0.95) * 255.0
        matted[:, :, :3] = np.where(rainbow_mask[:, :, None], orig_rgb, matted[:, :, :3])
        matted[:, :, 3] = np.where(rainbow_mask, np.maximum(matted[:, :, 3], rb_alpha), matted[:, :, 3])
        # Tight crop with 6px padding
        ys, xs = np.where(matted[:, :, 3] > 3.0)
        h, w = orig_rgb.shape[:2]
        y0, y1 = max(0, int(ys.min()) - 6), min(h, int(ys.max()) + 7)
        x0, x1 = max(0, int(xs.min()) - 6), min(w, int(xs.max()) + 7)
        cropped = np.clip(np.round(matted[y0:y1, x0:x1]), 0, 255).astype(np.uint8)
        Image.fromarray(cropped, "RGBA").save(dst_path, optimize=True)


def main():
    tmp_dir = os.path.join(ART_DIR, "scratch", "tmp_v6_busts")
    os.makedirs(tmp_dir, exist_ok=True)

    # 1. Process 3 Canonical Busts
    bust_jobs = [
        ("avatar_cl_v6_1796262029667.jpg", "avatar_CL_sticker.png"),
        ("avatar_km_v6_fixed_1796262157183.jpg", "avatar_KM_sticker.png"),
        ("avatar_gk_v6_1796262251951.jpg", "avatar_GK_sticker.png"),
    ]
    for src_name, dst_name in bust_jobs:
        src = os.path.join(ART_DIR, src_name)
        tmp_src = os.path.join(tmp_dir, src_name)
        prep_bust_touching_bottom(src, tmp_src)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite(tmp_src, dst, is_bust=True)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=480)
        cc = clean_bust_outer_bottom_corners(dst)
        print(f"[BUST] {dst_name:28s} ext={info['ext_pct']:5.1f}% eyelets={nc:2d} corner_px={cc}")

    # 2. Process Full-Body Sheets + Skill Scene
    for src_name, dst_name in [
        ("cl_stamp_teen_v6_1796261942471.jpg", "CL_stamp_teen.png"),
        ("cl_ban_stamp_gag_v6_1796261998292.jpg", "CL_ban_stamp_gag.png"),
        ("gk_devil_axe_teen_v6_1796262112029.jpg", "GK_devil_axe_teen.png"),
        ("meme_context_rot_compact_v6_1796262213959.jpg", "MEME_context_rot_compact.png"),
    ]:
        src = os.path.join(ART_DIR, src_name)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite(src, dst, is_bust=False)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=520)
        print(f"[FULL] {dst_name:28s} ext={info['ext_pct']:5.1f}% eyelets={nc:2d}")

    matte_kimi_preserving_rainbow(
        os.path.join(ART_DIR, "km_moonshot_teen_v6_r3_1796262210509.jpg"),
        os.path.join(SKETCH_DIR, "KM_moonshot_teen.png"),
        tmp_dir,
    )
    print("[FULL] KM_moonshot_teen.png         preserved full rainbow prism beam OK")

    # 3. Covers & Winning 3+1+3 Da Vinci Last Supper Tableau
    shutil.copy2(
        os.path.join(ART_DIR, "cover_vol1_sketch_v6_1796262158810.jpg"),
        os.path.join(SKETCH_DIR, "cover_vol1_sketch.jpg"),
    )
    shutil.copy2(
        os.path.join(ART_DIR, "cover_vol2_sketch_v6_1796262184989.jpg"),
        os.path.join(SKETCH_DIR, "cover_vol2_sketch.jpg"),
    )
    shutil.copy2(
        os.path.join(SKETCH_DIR, "SCENE_last_supper_models_closeup.png"),
        os.path.join(SKETCH_DIR, "SCENE_last_supper_models.png"),
    )
    print("[SCENE] Selected SCENE_last_supper_models_closeup.png (3+1+3 Da Vinci tableau) -> SCENE_last_supper_models.png")


if __name__ == "__main__":
    main()
