# -*- coding: utf-8 -*-
"""
v11 Art Pipeline Director Script:
Processes the unified ChatGPT Q-version hand-drawn illustration suite from `形象/`
into `assets/characters_v3_sketch/` without modifying any original files in `形象/` or `backup_v10_text/`.

Outputs (49 total):
  - 2 Covers (1600x1200, #FFFDF6 seamless border, quality=94, subsampling=0, border16_max_diff==0)
  - 1 Last Supper wide tableau (1920x1080, soft rounded #FFFDF6 vignette)
  - 9 Main character full-body sprites (width <= 1200, 8px breathing margin)
  - 4 New ecosystem character full-body sprites (width <= 1200, 8px breathing margin)
  - 9 Single-character situational illustrations (width <= 1200, 8px breathing margin)
  - 6 Multi-character comic scenes (width <= 1500, 8px breathing margin)
  - 9 Main bust stickers from `_2` (width <= 1200, 6px margin)
  - 9 Alternate bust stickers from `_1` (width <= 1200, 6px margin)

Generates light blue-grey checkerboard QA contact sheets in scratch for visual inspection.
"""
import os
import shutil
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "形象")
OUT_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")
SCRATCH_DIR = os.path.join(
    r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204",
    "scratch",
)
BACKUP_DIR = os.path.join(SCRATCH_DIR, "backup_prev_characters_v3_sketch")

WARM_CREAM = np.array([255.0, 253.0, 246.0], dtype=np.float32)  # #FFFDF6


def dilate_bool(mask: np.ndarray, size: int) -> np.ndarray:
    if size <= 1:
        return mask.copy()
    im = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.array(im.filter(ImageFilter.MaxFilter(size))) > 127


def flood_exterior_4conn(barrier: np.ndarray) -> np.ndarray:
    """4-connected BFS strictly from the 4 outer borders against boolean barrier."""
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


def process_seamless_cover(
    src_path: str,
    dst_path: str,
    target_size: tuple[int, int] = (1600, 1200),
    edge_fade_px: int = 18,
    quality: int = 94,
) -> dict:
    """
    Smoothly resize cover to target_size (LANCZOS), flood-fill outer warm/white paper
    pixels to exact #FFFDF6 (255, 253, 246) with soft feathering, verify border16_max_diff == 0.
    """
    im = Image.open(src_path).convert("RGB")
    if im.size != target_size:
        im = im.resize(target_size, Image.Resampling.LANCZOS)

    rgb = np.array(im, dtype=np.float32)
    h, w, _ = rgb.shape
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    paper_cand = (lum >= 238.0) & (chroma <= 20.0) & (rgb[:, :, 0] >= rgb[:, :, 2] - 2.0)
    bg_ext = flood_exterior_4conn(~paper_cand)

    bg_d1 = dilate_bool(bg_ext, 3) & (~bg_ext) & (lum >= 215.0) & (chroma <= 24.0)
    bg_d2 = (
        dilate_bool(bg_ext | bg_d1, 3)
        & (~bg_ext)
        & (~bg_d1)
        & (lum >= 225.0)
        & (chroma <= 22.0)
    )

    out = rgb.copy()
    out[bg_ext] = WARM_CREAM
    out[bg_d1] = 0.35 * out[bg_d1] + 0.65 * WARM_CREAM
    out[bg_d2] = 0.70 * out[bg_d2] + 0.30 * WARM_CREAM

    # Ensure outer 16px border is pure #FFFDF6 without harsh cuts
    border16_non_bg = (
        (~bg_ext[:16, :]).any()
        or (~bg_ext[-16:, :]).any()
        or (~bg_ext[:, :16]).any()
        or (~bg_ext[:, -16:]).any()
    )
    if border16_non_bg:
        yy, xx = np.mgrid[0:h, 0:w]
        dist_edge = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx))
        t = np.clip(dist_edge.astype(np.float32) / float(edge_fade_px), 0.0, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        out = out * t[:, :, None] + WARM_CREAM[None, None, :] * (1.0 - t[:, :, None])
        # Lock outer 16px strictly to #FFFDF6
        bmask_force = np.zeros((h, w), dtype=bool)
        bmask_force[:16, :] = True
        bmask_force[-16:, :] = True
        bmask_force[:, :16] = True
        bmask_force[:, -16:] = True
        out[bmask_force] = WARM_CREAM

    out_u8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    Image.fromarray(out_u8, mode="RGB").save(dst_path, quality=quality, subsampling=0)

    check = np.array(Image.open(dst_path).convert("RGB"))
    ch, cw, _ = check.shape
    bmask = np.zeros((ch, cw), dtype=bool)
    bmask[:16, :] = True
    bmask[-16:, :] = True
    bmask[:, :16] = True
    bmask[:, -16:] = True
    b_px = check[bmask]
    exact_pct = (
        float((b_px == np.array([255, 253, 246], dtype=np.uint8)).all(axis=1).mean()) * 100.0
    )
    max_diff = int(np.abs(b_px.astype(np.int16) - np.array([255, 253, 246])).max())

    return {
        "dst": os.path.basename(dst_path),
        "shape": check.shape,
        "ext_pct": round(float(bg_ext.mean()) * 100.0, 1),
        "fg_coverage_pct": round((1.0 - float(bg_ext.mean())) * 100.0, 1),
        "border16_exact_pct": round(exact_pct, 2),
        "border16_max_diff": max_diff,
    }


def process_last_supper_vignette(
    src_path: str,
    dst_path: str,
    target_size: tuple[int, int] = (1920, 1080),
    fade_px: int = 20,
) -> dict:
    """
    Resize SCENE_last_supper_models.png to 1920x1080 (LANCZOS) and apply a smooth
    rounded-rectangle #FFFDF6-friendly alpha vignette over the outer ~20px.
    """
    im = Image.open(src_path).convert("RGB")
    if im.size != target_size:
        im = im.resize(target_size, Image.Resampling.LANCZOS)

    rgb = np.array(im, dtype=np.float32)
    h, w, _ = rgb.shape

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = 28.0
    hx = (w - 1) * 0.5 - r - 2.0
    hy = (h - 1) * 0.5 - r - 2.0
    qx = np.abs(xx - (w - 1) * 0.5) - hx
    qy = np.abs(yy - (h - 1) * 0.5) - hy
    out_dist = (
        np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0))
        + np.minimum(np.maximum(qx, qy), 0.0)
        - r
    )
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


def matte_sprite_v11(
    src_path: str,
    dst_path: str,
    max_width: int = 1200,
    crop_padding: int = 8,
) -> dict:
    """
    Hole-proof v11 matting for ChatGPT unified hand-drawn sprites, scenes, and stickers:
      1. Resize proportionally with LANCZOS so width <= max_width (1200 for sprites/solo, 1500 for scenes).
      2. Pad 12px pure white around all 4 sides so border-touching strokes (e.g. ERNIE) stay sealed.
      3. Build strengthened closed barrier: MaxFilter(5) over (lum < 215 | chroma >= 12).
      4. Flood-fill strictly from the 4 outer canvas borders (4-connected).
         NEVER punches interior white regions (speech bubbles, sclera, scales, white notes, books).
      5. Peel back 2px of pure paper-white buffer ((lum > 236) & (chroma < 7) & ~ink_barrier)
         without crossing any ink pixel, so edges meet the real charcoal/pastel contour.
      6. Outer-slope anti-aliased edge unmixing (up to 3px inward):
         - Where local dark ink core exists (core_lum <= 145), blend unmixed RGB toward local ink core RGB.
         - Where outer edge is soft un-outlined pastel/glow (core_lum > 145), unmix softly against white
           preserving pastel chroma rather than forcing dark cocoa.
      7. Crop tight to foreground alpha > 2 with `crop_padding` breathing margin.
    """
    src = Image.open(src_path)
    if src.mode == "RGBA":
        bg = Image.new("RGBA", src.size, (255, 255, 255, 255))
        rgb_im = Image.alpha_composite(bg, src).convert("RGB")
    else:
        rgb_im = src.convert("RGB")

    if rgb_im.width > max_width:
        new_h = max(1, int(round(rgb_im.height * (max_width / float(rgb_im.width)))))
        rgb_im = rgb_im.resize((max_width, new_h), Image.Resampling.LANCZOS)

    pad = 12
    padded_im = Image.new("RGB", (rgb_im.width + 2 * pad, rgb_im.height + 2 * pad), (255, 255, 255))
    padded_im.paste(rgb_im, (pad, pad))

    rgb = np.array(padded_im, dtype=np.float32)
    h, w, _ = rgb.shape
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    ink_barrier = (lum < 215.0) | (chroma >= 12.0)
    closed_barrier = dilate_bool(ink_barrier, 5)
    ext = flood_exterior_4conn(closed_barrier)

    # Peel back the 2px dilation buffer strictly into neutral paper white
    paper_white = (~ink_barrier) & (lum > 236.0) & (chroma < 7.0)
    for _ in range(2):
        ext = ext | (dilate_bool(ext, 3) & paper_white)

    # Local ink-core estimation for clean anti-aliased outer slope
    core_r = np.array(padded_im.getchannel(0).filter(ImageFilter.MinFilter(7)), dtype=np.float32)
    core_g = np.array(padded_im.getchannel(1).filter(ImageFilter.MinFilter(7)), dtype=np.float32)
    core_b = np.array(padded_im.getchannel(2).filter(ImageFilter.MinFilter(7)), dtype=np.float32)
    core_lum = 0.299 * core_r + 0.587 * core_g + 0.114 * core_b

    has_dark_core = core_lum <= 145.0
    eff_core_r = np.where(has_dark_core, core_r, 74.0)
    eff_core_g = np.where(has_dark_core, core_g, 59.0)
    eff_core_b = np.where(has_dark_core, core_b, 53.0)
    eff_core_lum = np.clip(0.299 * eff_core_r + 0.587 * eff_core_g + 0.114 * eff_core_b, 42.0, 130.0)

    outer_slope = np.zeros((h, w), dtype=bool)
    frontier = ext.copy()
    for _ in range(3):
        dil = dilate_bool(frontier, 3)
        step_px = dil & (~ext) & (~outer_slope)
        valid = step_px & (lum > eff_core_lum + 14.0) & (lum > 110.0)
        if not valid.any():
            break
        outer_slope |= valid
        frontier = valid

    alpha = np.where(ext, 0.0, 1.0).astype(np.float32)
    out_rgb = rgb.copy()

    # Branch A: dark charcoal/ink outer slope
    denom = np.maximum(250.0 - eff_core_lum, 40.0)
    raw_a = np.clip((250.0 - lum) / denom, 0.0, 1.0)
    dark_a = np.where(raw_a < 0.06, 0.0, np.power(raw_a, 1.12))

    core_rgb = np.stack([eff_core_r, eff_core_g, eff_core_b], axis=2)
    safe_dark_a = np.maximum(dark_a, 0.12)[:, :, None]
    unmixed_dark = np.clip((rgb - (1.0 - dark_a[:, :, None]) * 255.0) / safe_dark_a, 0.0, 255.0)
    w_core = np.clip((0.80 - dark_a) / 0.50, 0.0, 1.0)[:, :, None]
    dark_slope_rgb = (1.0 - w_core) * unmixed_dark + w_core * core_rgb

    # Branch B: soft un-outlined pastel edge (keep pastel hue cleanly unmixed against white)
    pastel_a = np.clip(
        np.maximum((chroma - 5.0) / 26.0, (251.0 - lum) / 55.0),
        0.16,
        0.96,
    )
    pastel_unmixed = np.clip(
        (rgb - (1.0 - pastel_a[:, :, None]) * 255.0) / np.maximum(pastel_a[:, :, None], 0.30),
        0.0,
        255.0,
    )
    pastel_slope_rgb = 0.55 * rgb + 0.45 * pastel_unmixed

    is_pastel_edge = outer_slope & (~has_dark_core) & (chroma >= 10.0)
    is_dark_edge = outer_slope & (~is_pastel_edge)

    alpha = np.where(is_dark_edge, dark_a, alpha)
    alpha = np.where(is_pastel_edge, pastel_a, alpha)
    out_rgb = np.where(is_dark_edge[:, :, None], dark_slope_rgb, out_rgb)
    out_rgb = np.where(is_pastel_edge[:, :, None], pastel_slope_rgb, out_rgb)

    trans = alpha <= 0.005
    alpha[trans] = 0.0
    out_rgb[trans] = np.array([74.0, 59.0, 53.0], dtype=np.float32)

    # Build padded RGBA (outer `pad` px are Alpha=0) so border-touching strokes
    # like ERNIE keep full `crop_padding` transparent margin on all 4 sides
    ext_inner = ext[pad:-pad, pad:-pad]
    rgba_padded = np.zeros((h, w, 4), dtype=np.uint8)
    rgba_padded[:, :, :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    rgba_padded[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    fg_coverage_pct = float((rgba_padded[pad:-pad, pad:-pad, 3] > 10).mean()) * 100.0

    fg_ys, fg_xs = np.where(rgba_padded[:, :, 3] > 2)
    if len(fg_ys) > 0:
        y0 = max(0, int(fg_ys.min()) - crop_padding)
        y1 = min(h, int(fg_ys.max()) + 1 + crop_padding)
        x0 = max(0, int(fg_xs.min()) - crop_padding)
        x1 = min(w, int(fg_xs.max()) + 1 + crop_padding)
        rgba = rgba_padded[y0:y1, x0:x1]
    else:
        rgba = rgba_padded[pad:-pad, pad:-pad]

    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(dst_path, optimize=True)

    return {
        "dst": os.path.basename(dst_path),
        "shape": rgba.shape,
        "ext_pct": round(float(ext_inner.mean()) * 100.0, 1),
        "fg_coverage_pct": round(fg_coverage_pct, 1),
    }


def make_checkerboard_bg(width: int, height: int, tile: int = 16) -> Image.Image:
    """Light blue-grey transparency checkerboard for QA inspection."""
    yy, xx = np.mgrid[0:height, 0:width]
    odd = ((yy // tile) + (xx // tile)) % 2 == 1
    bg = np.empty((height, width, 4), dtype=np.uint8)
    bg[~odd] = [212, 224, 236, 255]
    bg[odd] = [188, 204, 220, 255]
    return Image.fromarray(bg, mode="RGBA")


def save_qa_sheet(items: list[tuple[str, str]], out_path: str, cols: int, cell_w: int, cell_h: int):
    rows = (len(items) + cols - 1) // cols
    sheet = make_checkerboard_bg(cols * cell_w, rows * cell_h, tile=16)
    draw = ImageDraw.Draw(sheet)
    for idx, (label, fn) in enumerate(items):
        r, c = divmod(idx, cols)
        p = os.path.join(OUT_DIR, fn)
        im_item = Image.open(p).convert("RGBA")
        sc = min((cell_w - 24) / im_item.width, (cell_h - 36) / im_item.height)
        nw, nh = max(1, int(im_item.width * sc)), max(1, int(im_item.height * sc))
        im_r = im_item.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = c * cell_w + (cell_w - nw) // 2
        oy = r * cell_h + 22 + (cell_h - 28 - nh) // 2
        sheet.alpha_composite(im_r, (ox, oy))
        draw.rectangle([c * cell_w, r * cell_h, (c + 1) * cell_w - 1, r * cell_h + 20], fill=(35, 45, 60, 220))
        draw.text((c * cell_w + 6, r * cell_h + 4), f"{label}: {fn}", fill=(255, 255, 255, 255))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.convert("RGB").save(out_path, quality=92)
    print(f"[QA] Saved checkerboard sheet -> {out_path}")


def backup_existing_targets(target_names: list[str]):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    backed = []
    new_files = []
    for name in target_names:
        dst = os.path.join(OUT_DIR, name)
        bak = os.path.join(BACKUP_DIR, name)
        if os.path.exists(dst):
            if not os.path.exists(bak):
                shutil.copy2(dst, bak)
                backed.append(name)
        else:
            new_files.append(name)
    print(f"[BACKUP] Dir={BACKUP_DIR} | Newly backed up={len(backed)} | New targets={len(new_files)}")
    if new_files:
        print(f"[NEW   ] {', '.join(new_files)}")


def main():
    covers = [
        ("cover_vol1_sketch.jpg", "cover_vol1_sketch.jpg"),
        ("cover_vol2_sketch.jpg", "cover_vol2_sketch.jpg"),
    ]
    last_supper = ("SCENE_last_supper_models.png", "SCENE_last_supper_models.png")

    full_main = [
        ("DS_maid_teen.png", "DS_maid_teen.png"),
        ("GP_disclaimer_dragon.png", "GP_disclaimer_dragon.png"),
        ("CL_stamp_teen.png", "CL_stamp_teen.png"),
        ("GM_applause_chaos.png", "GM_applause_chaos.png"),
        ("QW_guofeng_teen.png", "QW_guofeng_teen.png"),
        ("KM_moonshot_teen.png", "KM_moonshot_teen.png"),
        ("SD_seedance_teen.png", "SD_seedance_teen.png"),
        ("GK_devil_axe_teen.png", "GK_devil_axe_teen.png"),
        ("GLM_fox_teen.png", "GLM_fox_teen.png"),
    ]
    full_new4 = [
        (os.path.join("Q版AI拟人-服饰原设篇", "Llama-单人特色.png"), "LLAMA_open_weights_teen.png"),
        (os.path.join("Q版AI拟人-服饰原设篇", "Mistral-单人特色.png"), "MISTRAL_baguette_cat_teen.png"),
        (os.path.join("Q版AI拟人-服饰原设篇", "MiniMax-单人特色.png"), "MINIMAX_conch_teen.png"),
        (os.path.join("Q版AI拟人-服饰原设篇", "ERNIE-单人特色.png"), "ERNIE_scholar_teen.png"),
    ]
    solo_scenes = [
        ("CL_ban_stamp_gag.png", "CL_ban_stamp_gag.png"),
        ("DS_not_fat_teen.png", "DS_not_fat_teen.png"),
        ("DS_airplane_soul.png", "DS_airplane_soul.png"),
        ("DS_server_busy.png", "DS_server_busy.png"),
        ("DS_thinking_40s.png", "DS_thinking_40s.png"),
        ("GP_sycophancy_mint.png", "GP_sycophancy_mint.png"),
        ("GP_coding_rescue.png", "GP_coding_rescue.png"),
        ("KM_prism_reading.png", "KM_prism_reading.png"),
        ("SD_dual_stream_sync.png", "SD_dual_stream_sync.png"),
    ]
    multi_scenes = [
        ("tea_party_duo.png", "tea_party_duo.png"),
        ("SCENE_qwen_milktea_free.png", "SCENE_qwen_milktea_free.png"),
        ("SCENE_tibo_reset_62luna.png", "SCENE_tibo_reset_62luna.png"),
        ("MEME_context_rot_compact.png", "MEME_context_rot_compact.png"),
        ("MEME_literal_squirrel_fish.png", "MEME_literal_squirrel_fish.png"),
        ("MEME_vibe_coding_jenga.png", "MEME_vibe_coding_jenga.png"),
    ]
    chars = ["DS", "CL", "GP", "GM", "QW", "KM", "SD", "GK", "GLM"]
    stickers_main = [(f"avatar_{c}_sticker_2.png", f"avatar_{c}_sticker.png") for c in chars]
    stickers_alt = [(f"avatar_{c}_sticker_1.png", f"avatar_{c}_sticker_alt.png") for c in chars]

    all_targets = (
        [d for _, d in covers]
        + [last_supper[1]]
        + [d for _, d in full_main + full_new4 + solo_scenes + multi_scenes + stickers_main + stickers_alt]
    )
    backup_existing_targets(all_targets)

    results = []

    for src_rel, dst_name in covers:
        info = process_seamless_cover(
            os.path.join(SRC_DIR, src_rel),
            os.path.join(OUT_DIR, dst_name),
            target_size=(1600, 1200),
            quality=94,
        )
        info["extra"] = (
            f"border16_exact={info['border16_exact_pct']}% max_diff={info['border16_max_diff']}"
        )
        results.append(("COVER", info))

    supper_info = process_last_supper_vignette(
        os.path.join(SRC_DIR, last_supper[0]),
        os.path.join(OUT_DIR, last_supper[1]),
        target_size=(1920, 1080),
        fade_px=20,
    )
    supper_info["extra"] = "rounded_vignette_20px"
    results.append(("SUPPR", supper_info))

    for tag, job_list, max_w, pad_px in [
        ("FULL", full_main, 1200, 8),
        ("NEW4", full_new4, 1200, 8),
        ("SOLO", solo_scenes, 1200, 8),
        ("MEME", multi_scenes, 1500, 8),
        ("STK2", stickers_main, 1200, 6),
        ("STK1", stickers_alt, 1200, 6),
    ]:
        for src_rel, dst_name in job_list:
            info = matte_sprite_v11(
                os.path.join(SRC_DIR, src_rel),
                os.path.join(OUT_DIR, dst_name),
                max_width=max_w,
                crop_padding=pad_px,
            )
            results.append((tag, info))

    for tag, info in results:
        print(
            f"[{tag:5s}] {info['dst']:32s} shape={str(info['shape']):18s} "
            f"ext={info['ext_pct']:5.1f}% fg={info['fg_coverage_pct']:5.1f}% {info.get('extra', '')}"
        )

    print(f"\n[TOTAL] Processed {len(results)} files -> {OUT_DIR}")

    # Generate 3 checkerboard QA sheets in scratch
    sheet1_items = [("FULL", d) for _, d in full_main] + [("NEW4", d) for _, d in full_new4] + [("SOLO", d) for _, d in solo_scenes]
    save_qa_sheet(sheet1_items, os.path.join(SCRATCH_DIR, "v11_qa_1_full_new_solo.png"), cols=5, cell_w=380, cell_h=400)

    sheet2_items = [("COVER", d) for _, d in covers] + [("SUPPR", last_supper[1])] + [("MEME", d) for _, d in multi_scenes]
    save_qa_sheet(sheet2_items, os.path.join(SCRATCH_DIR, "v11_qa_2_covers_scenes.png"), cols=3, cell_w=640, cell_h=440)

    sheet3_items = [("STK2", d) for _, d in stickers_main] + [("STK1", d) for _, d in stickers_alt]
    save_qa_sheet(sheet3_items, os.path.join(SCRATCH_DIR, "v11_qa_3_stickers.png"), cols=6, cell_w=320, cell_h=340)


if __name__ == "__main__":
    main()
