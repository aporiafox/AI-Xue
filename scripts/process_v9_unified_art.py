# -*- coding: utf-8 -*-
"""
Process all 22 v9 unified art assets cleanly into assets/characters_v3_sketch/,
fix the isolated horizontal floor line on QW_guofeng_teen.png,
seamlessly map cover backgrounds to #FFFDF6 (255, 253, 246),
and apply a soft rounded vignette to SCENE_last_supper_models.png.
"""
import os
import shutil
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

from clean_sketch_matte import dilate_bool, build_bust_bottom_seal
from process_v5_all_new_assets import (
    prep_bust_touching_bottom,
    clear_perimeter_hair_eyelets_only,
)
from process_v6_assets import clean_bust_outer_bottom_corners

ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")
SCRATCH_DIR = os.path.join(
    r"C:\Users\admin\.gemini\antigravity\brain\2118b590-3de5-409b-a280-a03b3786454c",
    "scratch",
)


def _flood_exterior_4conn(barrier: np.ndarray) -> np.ndarray:
    """4-connected BFS from all 4 image borders against boolean barrier."""
    h, w = barrier.shape
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if not barrier[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if not barrier[h - 1, x] and not ext[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if not barrier[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if not barrier[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        if cy > 0 and not ext[cy - 1, cx] and not barrier[cy - 1, cx]:
            ext[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and not ext[cy + 1, cx] and not barrier[cy + 1, cx]:
            ext[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not ext[cy, cx - 1] and not barrier[cy, cx - 1]:
            ext[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and not ext[cy, cx + 1] and not barrier[cy, cx + 1]:
            ext[cy, cx + 1] = True
            q.append((cy, cx + 1))
    return ext


def clean_crayon_sprite_v9(
    src_path: str,
    dst_path: str,
    is_bust: bool = False,
    preserve_rainbow: bool = False,
    is_scene: bool = False,
    crop_padding: int = 6,
) -> dict:
    """
    Upgraded crayon/sketch matting with pinhole-closed exterior BFS barrier:
      - strict_ink = (lum < 204.0) | ((chroma >= 13.0) & (lum < 236.0))
      - Uses MaxFilter(3)-closed barrier ONLY during exterior BFS so 1-2px dry-crayon
        pinholes NEVER leak into champagne-blonde hair (GK), cream sleeves, or pale cyan tulle (SD).
      - Peels back 1px of ext into pure paper white ((lum > 236) & (chroma < 6)) so edges meet real ink.
      - Optional rainbow/pastel beam preservation ((chroma >= 11) & (lum >= 186) & (lum <= 251))
        restoring soft original RGB + proportional alpha on un-outlined beams.
      - Geodesic outer-slope dark ink-core unmixing on non-rainbow outer edges.
    """
    src = Image.open(src_path)
    if src.mode == "RGBA":
        bg = Image.new("RGBA", src.size, (255, 255, 255, 255))
        rgb_im = Image.alpha_composite(bg, src).convert("RGB")
    else:
        rgb_im = src.convert("RGB")

    rgb = np.array(rgb_im, dtype=np.float32)
    h, w, _ = rgb.shape
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    strict_ink = (lum < 204.0) | ((chroma >= 13.0) & (lum < 236.0))
    if preserve_rainbow:
        rainbow_mask = (chroma >= 11.0) & (lum >= 186.0) & (lum <= 251.0)
        ink_for_barrier = strict_ink | rainbow_mask
    else:
        rainbow_mask = np.zeros((h, w), dtype=bool)
        ink_for_barrier = strict_ink

    bust_seal = (
        build_bust_bottom_seal(ink_for_barrier, rgb)
        if is_bust
        else np.zeros((h, w), dtype=bool)
    )

    # Close 1-2px hairline pinholes ONLY for exterior BFS
    closed_barrier = dilate_bool(ink_for_barrier, 3) | bust_seal
    ext = _flood_exterior_4conn(closed_barrier)

    # Peel back 1px of dilation strictly into neutral paper white so edges touch real ink
    ext = ext | (
        dilate_bool(ext, 3)
        & (~ink_for_barrier)
        & (~bust_seal)
        & (lum > 236.0)
        & (chroma < 6.0)
    )

    # If preserving rainbow, also compute dark-only exterior to identify un-outlined pastel beams
    if preserve_rainbow:
        bust_seal_strict = (
            build_bust_bottom_seal(strict_ink, rgb)
            if is_bust
            else np.zeros((h, w), dtype=bool)
        )
        ext_dark = _flood_exterior_4conn(dilate_bool(strict_ink, 3) | bust_seal_strict)
        ext_dark = ext_dark | (
            dilate_bool(ext_dark, 3)
            & (~strict_ink)
            & (~bust_seal_strict)
            & (lum > 236.0)
            & (chroma < 6.0)
        )
        # Un-outlined pastel beam/glow outside dark ink silhouette
        rb_beam = rainbow_mask & (~ext) & ext_dark
    else:
        rb_beam = np.zeros((h, w), dtype=bool)

    # Pinched exterior pockets (hair curls, between legs/tails) - keep scenes conservative
    # so speech bubbles, tables, or white props are NEVER punched out!
    ext_near = dilate_bool(ext, 27)
    cand_hole = (~ext) & (~ink_for_barrier) & (~bust_seal)
    vis = np.zeros((h, w), dtype=bool)
    pockets = np.zeros((h, w), dtype=bool)
    pocket_count = 0
    if is_bust:
        max_pocket_area = int(0.0022 * h * w)
    elif is_scene:
        max_pocket_area = 650
    else:
        max_pocket_area = int(0.012 * h * w)

    ys_all, xs_all = np.where(cand_hole)
    for sy, sx in zip(ys_all, xs_all):
        if vis[sy, sx]:
            continue
        cq = deque([(sy, sx)])
        vis[sy, sx] = True
        pts_y = [sy]
        pts_x = [sx]
        near_ext = bool(ext_near[sy, sx])
        touches_bust_seal = False
        while cq:
            py, px = cq.popleft()
            for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                if 0 <= ny < h and 0 <= nx < w:
                    if bust_seal[ny, nx]:
                        touches_bust_seal = True
                    if cand_hole[ny, nx] and not vis[ny, nx]:
                        vis[ny, nx] = True
                        pts_y.append(ny)
                        pts_x.append(nx)
                        if ext_near[ny, nx]:
                            near_ext = True
                        cq.append((ny, nx))

        area = len(pts_y)
        if (not near_ext) or touches_bust_seal or area > max_pocket_area or area < 4:
            continue
        py_arr = np.array(pts_y)
        px_arr = np.array(pts_x)
        m_lum = float(lum[py_arr, px_arr].mean())
        m_chr = float(chroma[py_arr, px_arr].mean())
        p25_chr = float(np.percentile(chroma[py_arr, px_arr], 25))
        p80_lum = float(np.percentile(lum[py_arr, px_arr], 80))
        p80_g = float(np.percentile(rgb[py_arr, px_arr, 1], 80))
        if is_bust:
            is_bg_pocket = (p80_lum >= 247.0) and (m_lum >= 240.0) and (m_chr <= 4.0)
        elif is_scene:
            is_bg_pocket = (p80_lum >= 248.0) and (m_lum >= 243.0) and (m_chr <= 3.8)
        else:
            is_bg_pocket = (
                (p80_lum >= 246.0)
                and (p80_g >= 250.0)
                and (p25_chr <= 3.5)
                and (m_chr <= 6.4)
            )
        if is_bg_pocket:
            pockets[py_arr, px_arr] = True
            pocket_count += 1

    bg_mask = ext | pockets

    # Geodesic Outer-Slope Ink-Core Unmixing (excluding un-outlined pastel rainbow beam)
    core_r = np.array(rgb_im.getchannel(0).filter(ImageFilter.MinFilter(9)), dtype=np.float32)
    core_g = np.array(rgb_im.getchannel(1).filter(ImageFilter.MinFilter(9)), dtype=np.float32)
    core_b = np.array(rgb_im.getchannel(2).filter(ImageFilter.MinFilter(9)), dtype=np.float32)
    core_lum = 0.299 * core_r + 0.587 * core_g + 0.114 * core_b

    use_fallback = core_lum > 140.0
    core_r = np.where(use_fallback, 74.0, core_r)
    core_g = np.where(use_fallback, 59.0, core_g)
    core_b = np.where(use_fallback, 53.0, core_b)
    eff_core_lum = np.clip(0.299 * core_r + 0.587 * core_g + 0.114 * core_b, 42.0, 125.0)

    outer_slope = np.zeros((h, w), dtype=bool)
    frontier = bg_mask.copy()
    for _ in range(4):
        dil = dilate_bool(frontier, 3)
        step_px = dil & (~bg_mask) & (~outer_slope) & (~bust_seal) & (~rb_beam)
        valid = step_px & (lum > eff_core_lum + 14.0) & (lum > 105.0)
        if not valid.any():
            break
        outer_slope |= valid
        frontier = valid

    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    out_rgb = rgb.copy()

    denom = np.maximum(250.0 - eff_core_lum, 40.0)
    raw_a = np.clip((250.0 - lum) / denom, 0.0, 1.0)
    clean_a = np.where(raw_a < 0.06, 0.0, np.power(raw_a, 1.15))
    alpha = np.where(outer_slope, clean_a, alpha)

    core_rgb = np.stack([core_r, core_g, core_b], axis=2)
    safe_a = np.maximum(alpha, 0.12)[:, :, None]
    unmixed_rgb = np.clip((rgb - (1.0 - alpha[:, :, None]) * 255.0) / safe_a, 0.0, 255.0)
    w_core = np.clip((0.82 - alpha) / 0.50, 0.0, 1.0)[:, :, None]
    slope_rgb = (1.0 - w_core) * unmixed_rgb + w_core * core_rgb
    out_rgb = np.where(outer_slope[:, :, None], slope_rgb, out_rgb)

    # Restore soft original RGB & proportional alpha on un-outlined pastel rainbow beams
    if preserve_rainbow and rb_beam.any():
        rb_a = np.clip(np.maximum((chroma - 7.5) / 22.0, (251.0 - lum) / 55.0), 0.28, 0.94)
        # Soft paper-white unmix so pastel beam doesn't leave chalky halo on tinted cards
        rb_unmixed = np.clip(
            (rgb - (1.0 - rb_a[:, :, None]) * 255.0) / np.maximum(rb_a[:, :, None], 0.35),
            0.0,
            255.0,
        )
        rb_rgb = 0.55 * rgb + 0.45 * rb_unmixed
        alpha = np.where(rb_beam, rb_a, alpha)
        out_rgb = np.where(rb_beam[:, :, None], rb_rgb, out_rgb)

    trans = alpha <= 0.005
    alpha[trans] = 0.0
    out_rgb[trans] = np.array([74.0, 59.0, 53.0], dtype=np.float32)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    fg_coverage_pct = float((rgba[:, :, 3] > 10).mean()) * 100.0

    fg_ys, fg_xs = np.where(rgba[:, :, 3] > 2)
    if len(fg_ys) > 0:
        y0 = max(0, int(fg_ys.min()) - crop_padding)
        y1 = min(h, int(fg_ys.max()) + 1 + crop_padding)
        x0 = max(0, int(fg_xs.min()) - crop_padding)
        x1 = min(w, int(fg_xs.max()) + 1 + crop_padding)
        rgba = rgba[y0:y1, x0:x1]

    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(dst_path, optimize=True)

    return {
        "dst": os.path.basename(dst_path),
        "shape": rgba.shape,
        "ext_pct": round(float(ext.mean()) * 100.0, 1),
        "fg_coverage_pct": round(fg_coverage_pct, 1),
        "pockets_cleared": pocket_count,
        "rb_beam_px": int(rb_beam.sum()),
    }


def process_seamless_cover(src_path: str, dst_path: str, edge_fade_px: int = 18) -> dict:
    """
    Flood-fill background-connected light neutral/cream paper toward exact #FFFDF6 (255, 253, 246),
    feather softly at ink edges, and ensure all outer 16px border pixels equal (255, 253, 246)
    (with soft edge fade if any foreground illustration touches the original frame border).
    Saved with subsampling=0 so (255, 253, 246) stays exact in JPG!
    """
    target = np.array([255.0, 253.0, 246.0], dtype=np.float32)
    rgb = np.array(Image.open(src_path).convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    # Warm cream/white paper background in v9 covers has lum >= 239 and chroma <= 19
    paper_cand = (lum >= 239.0) & (chroma <= 19.0) & (rgb[:, :, 0] >= rgb[:, :, 2] - 1.0)
    bg_ext = _flood_exterior_4conn(~paper_cand)

    # Smooth feather: distance into non-bg ink boundary (2px feather)
    bg_d1 = dilate_bool(bg_ext, 3) & (~bg_ext) & (lum >= 215.0) & (chroma <= 24.0)
    bg_d2 = dilate_bool(bg_ext | bg_d1, 3) & (~bg_ext) & (~bg_d1) & (lum >= 225.0) & (chroma <= 22.0)

    out = rgb.copy()
    out[bg_ext] = target
    out[bg_d1] = 0.35 * out[bg_d1] + 0.65 * target
    out[bg_d2] = 0.70 * out[bg_d2] + 0.30 * target

    # Ensure outer 16px border is pure #FFFDF6 without harsh cuts:
    # For any edge where foreground touches within 16px (e.g. cover_vol2 bottom desk / left sleeve),
    # pad 16px #FFFDF6 around and softly blend the original outermost edge_fade_px into #FFFDF6.
    border16_non_bg = (
        (~bg_ext[:16, :]).any()
        or (~bg_ext[-16:, :]).any()
        or (~bg_ext[:, :16]).any()
        or (~bg_ext[:, -16:]).any()
    )
    if border16_non_bg:
        yy, xx = np.mgrid[0:h, 0:w]
        dist_edge = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx))
        # Fade outermost edge_fade_px gently to #FFFDF6 where not already bg
        t = np.clip(dist_edge.astype(np.float32) / float(edge_fade_px), 0.0, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        out = out * t[:, :, None] + target[None, None, :] * (1.0 - t[:, :, None])
        # Pad 16px pure #FFFDF6 border around canvas so outer 16px is strictly (255, 253, 246)
        padded = np.full((h + 32, w + 32, 3), target, dtype=np.float32)
        padded[16 : 16 + h, 16 : 16 + w] = out
        out = padded

    out_u8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    Image.fromarray(out_u8, mode="RGB").save(dst_path, quality=98, subsampling=0)

    # Read back saved JPG to verify outer 16px border values
    check = np.array(Image.open(dst_path).convert("RGB"))
    ch, cw, _ = check.shape
    bmask = np.zeros((ch, cw), dtype=bool)
    bmask[:16, :] = True
    bmask[-16:, :] = True
    bmask[:, :16] = True
    bmask[:, -16:] = True
    b_px = check[bmask]
    exact_pct = float((b_px == np.array([255, 253, 246], dtype=np.uint8)).all(axis=1).mean()) * 100.0
    max_diff = int(np.abs(b_px.astype(np.int16) - np.array([255, 253, 246])).max())

    return {
        "dst": os.path.basename(dst_path),
        "shape": check.shape,
        "ext_pct": round(float(bg_ext.mean()) * 100.0, 1),
        "fg_coverage_pct": round((1.0 - float(bg_ext.mean())) * 100.0, 1),
        "border16_exact_pct": round(exact_pct, 2),
        "border16_max_diff": max_diff,
    }


def process_last_supper_vignette(src_path: str, dst_path: str, fade_px: int = 20) -> dict:
    """
    Save SCENE_last_supper_models.png as RGBA with a smooth rounded-box vignette
    over the outermost ~20px so it melts gently into #FCFBF7 / gallery paper
    without any sharp rectangle border.
    """
    rgb = np.array(Image.open(src_path).convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Signed distance inside a rounded rectangle inset by 2px with corner radius 26px
    r = 26.0
    hx = (w - 1) * 0.5 - r - 2.0
    hy = (h - 1) * 0.5 - r - 2.0
    qx = np.abs(xx - (w - 1) * 0.5) - hx
    qy = np.abs(yy - (h - 1) * 0.5) - hy
    out_dist = np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(
        np.maximum(qx, qy), 0.0
    ) - r
    # out_dist <= 0 is inside; out_dist = -fade_px..0 fades alpha 1 -> 0
    t = np.clip(-out_dist / float(fade_px), 0.0, 1.0)
    alpha = t * t * (3.0 - 2.0 * t)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(dst_path, optimize=True)
    fg_cov = float((rgba[:, :, 3] > 10).mean()) * 100.0
    return {
        "dst": os.path.basename(dst_path),
        "shape": rgba.shape,
        "ext_pct": round(100.0 - fg_cov, 1),
        "fg_coverage_pct": round(fg_cov, 1),
    }


def clean_qw_floor_line(png_path: str) -> dict:
    """
    Clean the horizontal grey/taupe crayon floor line along the bottom of QW_guofeng_teen.png
    without damaging Qwen's shoes or the three matryoshka dolls.
    Walks downward from y=964..971 into shoes/dolls & their dark ink soles (lum <= 106),
    stopping at the lighter taupe floor stripe (lum 106..172, R >= B) and clearing all
    remaining floor-line pixels at y >= 972.
    """
    im = Image.open(png_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    y_seed_top = int(0.964 * h)  # ~963
    y_floor_zone = int(0.972 * h)  # ~971

    # Pixels allowed inside shoes/dolls below y_seed_top:
    # - bright doll pastel fills (lum > 172) or cool blue shoe fills (B > R + 8)
    # - dark crayon ink sole outlines (lum <= 106 & alpha >= 180)
    is_doll_or_shoe = (
        (alpha >= 180.0)
        & (
            (lum <= 106.0)
            | (lum > 172.0)
            | (arr[:, :, 2] > arr[:, :, 0] + 8.0)
        )
    )

    keep_bottom = np.zeros((h, w), dtype=bool)
    keep_bottom[:y_floor_zone, :] = alpha[:y_floor_zone, :] > 0

    q = deque()
    for x in range(w):
        if alpha[y_floor_zone - 1, x] > 10.0:
            keep_bottom[y_floor_zone - 1, x] = True
            q.append((y_floor_zone - 1, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy + 1, cx), (cy, cx - 1), (cy, cx + 1), (cy - 1, cx)):
            if (
                y_floor_zone <= ny < h
                and 0 <= nx < w
                and not keep_bottom[ny, nx]
                and is_doll_or_shoe[ny, nx]
            ):
                keep_bottom[ny, nx] = True
                q.append((ny, nx))

    # Keep 1px soft AA border strictly adjacent to kept dark shoe/doll soles
    keep_aa = dilate_bool(keep_bottom, 3) & (alpha > 0) & (lum <= 118.0)
    keep_all = keep_bottom | keep_aa

    cleared = (np.arange(h)[:, None] >= y_floor_zone) & (~keep_all) & (alpha > 0)
    n_cleared = int(cleared.sum())
    if n_cleared > 0:
        arr[cleared, 3] = 0.0
        arr[cleared, :3] = np.array([74.0, 59.0, 53.0], dtype=np.float32)
        out = np.clip(np.round(arr), 0, 255).astype(np.uint8)
        Image.fromarray(out, mode="RGBA").save(png_path, optimize=True)

    fg_cov = float((arr[:, :, 3] > 10.0).mean()) * 100.0
    return {
        "dst": os.path.basename(png_path),
        "shape": tuple(int(v) for v in arr.shape),
        "ext_pct": round(100.0 - fg_cov, 1),
        "fg_coverage_pct": round(fg_cov, 1),
        "floor_px_cleared": n_cleared,
    }


def main():
    tmp_dir = os.path.join(SCRATCH_DIR, "tmp_v9_busts")
    os.makedirs(tmp_dir, exist_ok=True)

    # Backup original QW_guofeng_teen.png once in scratch before cleaning
    qw_path = os.path.join(SKETCH_DIR, "QW_guofeng_teen.png")
    qw_bak = os.path.join(SCRATCH_DIR, "QW_guofeng_teen_orig_backup.png")
    if not os.path.exists(qw_bak) and os.path.exists(qw_path):
        shutil.copy2(qw_path, qw_bak)

    results = []

    # 1. 6 Bust Stickers
    bust_jobs = [
        ("avatar_ds_sticker_v9_1796283639687.jpg", "avatar_DS_sticker.png", False),
        ("avatar_glm_sticker_v9_1796284118002.jpg", "avatar_GLM_sticker.png", False),
        ("avatar_sd_sticker_v9_1796283664118.jpg", "avatar_SD_sticker.png", False),
        ("avatar_cl_sticker_v9_1796283804937.jpg", "avatar_CL_sticker.png", False),
        ("avatar_km_sticker_v9_1796283696593.jpg", "avatar_KM_sticker.png", True),
        ("avatar_gk_sticker_v9_1796283721105.jpg", "avatar_GK_sticker.png", False),
    ]
    for src_name, dst_name, rb in bust_jobs:
        src = os.path.join(ART_DIR, src_name)
        tmp_src = os.path.join(tmp_dir, src_name)
        prep_bust_touching_bottom(src, tmp_src)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite_v9(tmp_src, dst, is_bust=True, preserve_rainbow=rb)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=480)
        cc = clean_bust_outer_bottom_corners(dst)
        # Recompute fg_coverage_pct on final saved file
        final_rgba = np.array(Image.open(dst).convert("RGBA"))
        info["shape"] = final_rgba.shape
        info["fg_coverage_pct"] = round(float((final_rgba[:, :, 3] > 10).mean()) * 100.0, 1)
        info["extra"] = f"eyelets={nc} corner_px={cc} rb_px={info['rb_beam_px']}"
        results.append(("BUST", info))

    # 2. 9 Full-Body Sprites
    full_jobs = [
        ("cl_stamp_teen_v9_1796283803687.jpg", "CL_stamp_teen.png", False),
        ("km_moonshot_teen_v9_1796283657505.jpg", "KM_moonshot_teen.png", True),
        ("sd_seedance_teen_v9_1796283680747.jpg", "SD_seedance_teen.png", False),
        ("glm_fox_teen_v9_1796283707157.jpg", "GLM_fox_teen.png", False),
        ("gk_devil_axe_teen_v9_1796283735503.jpg", "GK_devil_axe_teen.png", False),
        ("cl_ban_stamp_gag_v9_1796283764413.jpg", "CL_ban_stamp_gag.png", False),
        ("gp_sycophancy_mint_v9_1796284140790.jpg", "GP_sycophancy_mint.png", False),
        ("km_prism_reading_v9_1796283885412.jpg", "KM_prism_reading.png", True),
        ("sd_dual_stream_sync_v9_1796283920624.jpg", "SD_dual_stream_sync.png", False),
    ]
    for src_name, dst_name, rb in full_jobs:
        src = os.path.join(ART_DIR, src_name)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite_v9(src, dst, is_bust=False, preserve_rainbow=rb)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=520)
        final_rgba = np.array(Image.open(dst).convert("RGBA"))
        info["shape"] = final_rgba.shape
        info["fg_coverage_pct"] = round(float((final_rgba[:, :, 3] > 10).mean()) * 100.0, 1)
        info["extra"] = f"eyelets={nc} rb_px={info['rb_beam_px']}"
        results.append(("FULL", info))

    # 3. 4 Multi-Character Memes/Scenes (keep all speech bubbles / tables / props intact!)
    scene_jobs = [
        ("tea_party_duo_v9_1796283937460.jpg", "tea_party_duo.png", False),
        ("scene_tibo_reset_62luna_v9_1796283885637.jpg", "SCENE_tibo_reset_62luna.png", False),
        ("meme_context_rot_compact_v9_1796283962328.jpg", "MEME_context_rot_compact.png", True),
        ("meme_vibe_coding_jenga_v9_1796283904713.jpg", "MEME_vibe_coding_jenga.png", False),
    ]
    for src_name, dst_name, rb in scene_jobs:
        src = os.path.join(ART_DIR, src_name)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite_v9(
            src, dst, is_bust=False, preserve_rainbow=rb, is_scene=True
        )
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=320)
        final_rgba = np.array(Image.open(dst).convert("RGBA"))
        info["shape"] = final_rgba.shape
        info["fg_coverage_pct"] = round(float((final_rgba[:, :, 3] > 10).mean()) * 100.0, 1)
        info["extra"] = f"eyelets={nc} rb_px={info['rb_beam_px']}"
        results.append(("MEME", info))

    # 4. 2 Seamless #FFFDF6 Covers
    for src_name, dst_name in [
        ("cover_vol1_sketch_v10_1796285341591.jpg", "cover_vol1_sketch.jpg"),
        ("cover_vol2_sketch_v9_1796283934680.jpg", "cover_vol2_sketch.jpg"),
    ]:
        info = process_seamless_cover(
            os.path.join(ART_DIR, src_name),
            os.path.join(SKETCH_DIR, dst_name),
        )
        info["extra"] = (
            f"border16_exact={info['border16_exact_pct']}% max_diff={info['border16_max_diff']}"
        )
        results.append(("COVER", info))

    # 5. 1 Last Supper Scene with soft 20px rounded vignette
    supper_info = process_last_supper_vignette(
        os.path.join(ART_DIR, "scene_last_supper_models_v10_1796286580283.jpg"),
        os.path.join(SKETCH_DIR, "SCENE_last_supper_models.png"),
        fade_px=20,
    )
    supper_info["extra"] = "rounded_vignette_20px"
    results.append(("SCENE", supper_info))

    # 6. Clean QW_guofeng_teen.png floor line (restore from backup if re-running)
    if os.path.exists(qw_bak):
        shutil.copy2(qw_bak, qw_path)
    qw_info = clean_qw_floor_line(qw_path)
    qw_info["extra"] = f"floor_px_cleared={qw_info['floor_px_cleared']}"
    results.append(("FIX", qw_info))

    # Summary print
    for tag, info in results:
        print(
            f"[{tag:5s}] {info['dst']:30s} shape={str(info['shape']):16s} "
            f"ext_pct={info['ext_pct']:5.1f}% fg_coverage_pct={info['fg_coverage_pct']:5.1f}% "
            f"{info.get('extra', '')}"
        )

    # Generate Amber QA Contact Sheet in scratch for visual verification
    qa_files = [info["dst"] for tag, info in results if tag in ("BUST", "FULL", "MEME", "FIX")]
    cols, rows = 5, 4
    cw, ch = 360, 360
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (249, 190, 129, 255))
    for idx, fn in enumerate(qa_files[: cols * rows]):
        r, c = divmod(idx, cols)
        im_item = Image.open(os.path.join(SKETCH_DIR, fn)).convert("RGBA")
        sc = min((cw - 24) / im_item.width, (ch - 24) / im_item.height)
        nw, nh = max(1, int(im_item.width * sc)), max(1, int(im_item.height * sc))
        im_r = im_item.resize((nw, nh), Image.Resampling.LANCZOS)
        sheet.alpha_composite(im_r, (c * cw + (cw - nw) // 2, r * ch + (ch - nh) // 2))
    qa_out = os.path.join(SCRATCH_DIR, "v9_amber_qa_sheet.png")
    sheet.convert("RGB").save(qa_out)
    print(f"[QA] Saved amber QA sheet -> {qa_out}")


if __name__ == "__main__":
    main()
