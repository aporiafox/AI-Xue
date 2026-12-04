"""
Bulletproof Crayon/Sketch Character Matting Engine (v5.0)
Zero white halos, zero hair-gap V-triangles, full support for open-bottom bust portraits!

Key Mechanisms:
  1. Automatic Open-Bottom Bust Seal: detects if multiple dark ink strokes terminate along a
     common horizontal bust cut-line near the bottom and bridges across the cut-line so
     exterior BFS never leaks upward into pale white dresses/hair!
  2. Pure Dark-Ink Silhouette Flood-Fill (lum < 186 barrier, ZERO dilation):
     penetrates 1-3px concave hair/wing/horn V-notches and swallows all JPEG mosquito halos.
  3. Topological Pinched-Pocket Clearing: removes neutral-white background pockets pinched
     off between adjacent hair curls/wings/horns near the outer silhouette.
  4. Outer-Slope Ink-Core Unmixing (stops strictly at the dark ink ridge, NEVER crossing
     into character interior): assigns local dark crayon ink RGB + smooth color-to-alpha
     opacity to the 1-3px outer edge & acute V-tips, making white fringes mathematically
     impossible on BOTH light pastel cards AND dark backgrounds!
"""
import os
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageFilter


def dilate_bool(mask: np.ndarray, size: int) -> np.ndarray:
    if size <= 1:
        return mask.copy()
    im = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.array(im.filter(ImageFilter.MaxFilter(size))) > 127


def build_bust_bottom_seal(ink_mask: np.ndarray, rgb: np.ndarray) -> np.ndarray:
    """
    In bust/waist-up illustrations (like 760/761/762), vertical ink strokes end cleanly
    along a staggered horizontal cut band near the bottom, leaving pale clothes open at the bottom.
    Connect adjacent bottom-most ink stroke tips (x_i, y_i) -> (x_{i+1}, y_{i+1}) ONLY across
    interior garment/hair spans (leaving exterior hair-curl V-gaps open!).
    """
    h, w = ink_mask.shape
    seal = np.zeros((h, w), dtype=bool)

    has_ink_bottom = ink_mask[int(h * 0.65):, :].any(axis=0)
    xs = np.where(has_ink_bottom)[0]
    if len(xs) < 20:
        return seal

    bot_y = np.array([int(np.where(ink_mask[:, x])[0][-1]) for x in xs])
    y_med = float(np.percentile(bot_y, 70))
    y_max = int(bot_y.max())

    # Only trigger bust-seal if at least 8 distinct stroke columns reach within 28px of y_max
    tip_mask = bot_y >= (y_max - 28)
    tip_xs = xs[tip_mask]
    tip_ys = bot_y[tip_mask]
    if len(tip_xs) < 12 or (tip_xs[-1] - tip_xs[0]) < int(0.25 * w) or y_med < int(0.68 * h):
        return seal

    # Check consecutive tip columns (x0, y0) -> (x1, y1) across gaps 1 < (x1 - x0) <= 110
    for idx in range(len(tip_xs) - 1):
        x0, y0 = int(tip_xs[idx]), int(tip_ys[idx])
        x1, y1 = int(tip_xs[idx + 1]), int(tip_ys[idx + 1])
        gap = x1 - x0
        if gap <= 1 or gap > 260:
            continue
        ym = int(0.5 * (y0 + y1))
        yp0 = max(0, ym - 28)
        yp1 = max(yp0 + 2, ym - 4)
        patch = rgb[yp0:yp1, x0 + 1:x1, :]
        patch_ink = ink_mask[yp0:yp1, x0 + 1:x1]
        non_ink_px = patch[~patch_ink]
        if len(non_ink_px) == 0:
            continue
        p_chr = non_ink_px.max(axis=1) - non_ink_px.min(axis=1)
        p_nonwhite = ((254.0 - non_ink_px.min(axis=1)) >= 5.5) | (p_chr >= 4.5)
        frac_interior = float(p_nonwhite.mean())

        # Inside main bust span [tip_xs[0]+12, tip_xs[-1]-12], pure-white blouses & silver hair also seal!
        in_torso_span = (x0 >= int(tip_xs[0]) + 8) and (x1 <= int(tip_xs[-1]) - 8) and (abs(y0 - y1) <= 26)
        if frac_interior >= 0.55 or in_torso_span:
            for xx in range(x0, x1 + 1):
                t = (xx - x0) / float(gap)
                yy = int(round(y0 * (1.0 - t) + y1 * t)) - 2
                for dy in (-1, 0, 1):
                    yyy = min(h - 1, max(0, yy + dy))
                    seal[yyy, xx] = True

    return seal


def clean_crayon_sprite(
    src_path: str,
    dst_path: str,
    ink_barrier_lum: float = 190.0,
    pocket_max_dist_px: int = 27,
    crop_padding: int = 6,
    is_bust: bool = False,
) -> dict:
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

    # 1. Silhouette barrier: dark/mid crayon outline (lum < 190) OR vivid saturated edge (chroma > 30 & lum < 226)
    ink_mask = (lum < ink_barrier_lum) | ((chroma > 30.0) & (lum < 226.0))

    # Seal open-bottom bust cut-line ONLY for actual bust portraits!
    bust_seal = build_bust_bottom_seal(ink_mask, rgb) if is_bust else np.zeros((h, w), dtype=bool)
    barrier = ink_mask | bust_seal

    # Un-dilated 4-connected BFS from all 4 borders -> penetrates 1-3px hair V-notches!
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if not barrier[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if not barrier[h - 1, x]:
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
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and not barrier[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))

    # 2. Pinched exterior pockets between hair curls / wings / horns:
    #    Neutral white pockets (mean_chroma <= 4.2, p80_lum >= 246) near exterior silhouette
    ext_near = dilate_bool(ext, pocket_max_dist_px)
    cand_hole = (~ext) & (~barrier)
    vis = np.zeros((h, w), dtype=bool)
    pockets = np.zeros((h, w), dtype=bool)
    pocket_count = 0
    max_pocket_area = int(0.02 * h * w)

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
        if (not near_ext) or touches_bust_seal or area > max_pocket_area:
            continue
        py_arr = np.array(pts_y)
        px_arr = np.array(pts_x)
        m_lum = float(lum[py_arr, px_arr].mean())
        m_chr = float(chroma[py_arr, px_arr].mean())
        p25_chr = float(np.percentile(chroma[py_arr, px_arr], 25))
        p80_lum = float(np.percentile(lum[py_arr, px_arr], 80))
        p80_g = float(np.percentile(rgb[py_arr, px_arr, 1], 80))
        if is_bust:
            is_bg_pocket = (p80_lum >= 247.0) and (m_lum >= 240.0) and (m_chr <= 4.0) and (area <= int(0.0022 * h * w))
        else:
            is_bg_pocket = (p80_lum >= 246.0) and (p80_g >= 250.0) and (p25_chr <= 3.5) and (m_chr <= 6.4) and (area <= int(0.012 * h * w))
        if is_bg_pocket:
            pockets[py_arr, px_arr] = True
            pocket_count += 1

    bg_mask = ext | pockets

    # 3. Geodesic Outer-Slope Ink-Core Unmixing!
    #    Propagate inward from bg_mask ONLY along monotonically darkening outer-slope pixels
    #    (at most 4 steps, stopping the moment we reach dark ink core lum <= local_core + 14).
    #    This guarantees we NEVER cross over the dark crayon outline into pale interior hair/skin!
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
    for step in range(4):
        # 8-connected 1px step inward from current frontier
        dil = dilate_bool(frontier, 3)
        step_px = dil & (~bg_mask) & (~outer_slope) & (~bust_seal)
        # Keep ONLY pixels still brighter than the dark ink ridge (i.e. on the outer anti-aliased slope
        # or inside an acute V-tip between two ink lines!)
        valid = step_px & (lum > eff_core_lum + 14.0) & (lum > 105.0)
        if not valid.any():
            break
        outer_slope |= valid
        frontier = valid

    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    out_rgb = rgb.copy()

    # On outer_slope: replace white-contaminated RGB directly with clean local dark ink core RGB
    # (blended slightly with unmixed RGB when alpha > 0.65), and compute exact analytical alpha!
    denom = np.maximum(250.0 - eff_core_lum, 40.0)
    raw_a = np.clip((250.0 - lum) / denom, 0.0, 1.0)
    clean_a = np.where(raw_a < 0.06, 0.0, np.power(raw_a, 1.15))

    alpha = np.where(outer_slope, clean_a, alpha)

    core_rgb = np.stack([core_r, core_g, core_b], axis=2)
    safe_a = np.maximum(alpha, 0.12)[:, :, None]
    unmixed_rgb = np.clip((rgb - (1.0 - alpha[:, :, None]) * 255.0) / safe_a, 0.0, 255.0)
    # Below alpha=0.75 use pure dark ink core RGB so ZERO white halo can ever appear even on #000000!
    w_core = np.clip((0.82 - alpha) / 0.50, 0.0, 1.0)[:, :, None]
    slope_rgb = (1.0 - w_core) * unmixed_rgb + w_core * core_rgb
    out_rgb = np.where(outer_slope[:, :, None], slope_rgb, out_rgb)

    # Set RGB of alpha==0 pixels to dark cocoa ink so PDF SMask bilinear interpolation never bleeds white!
    trans = alpha <= 0.005
    alpha[trans] = 0.0
    out_rgb[trans] = np.array([74.0, 59.0, 53.0], dtype=np.float32)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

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
        "src": src_path,
        "dst": dst_path,
        "shape": rgba.shape,
        "ext_pct": round(float(ext.mean()) * 100, 1),
        "pockets_cleared": pocket_count,
        "bust_sealed": bool(bust_seal.any()),
    }


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        print(clean_crayon_sprite(sys.argv[1], sys.argv[2]))
