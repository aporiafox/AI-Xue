"""
Process all v5 upgraded assets:
- Auto-trim bottom white margin on open busts BEFORE clean_crayon_sprite(is_bust=True)
  so open-bottom white blouses / silver hair strands are 100% sealed at y = h - 1!
- Clear ONLY tiny perimeter hair eyelets (<= 500 px) adjacent to exterior.
"""
import os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter
from clean_sketch_matte import clean_crayon_sprite

ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")


def prep_bust_touching_bottom(src_path: str, tmp_path: str):
    """Trim bottom empty white margin up to 4px above the lowest dark crayon stroke
    so the open bust cut sits flush on the bottom border and seals 100% cleanly!"""
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    ink_rows = np.where((lum < 155.0).sum(axis=1) >= 8)[0]
    if len(ink_rows) > 0:
        y_cut = max(int(arr.shape[0] * 0.5), int(ink_rows[-1]) - 3)
        im = im.crop((0, 0, im.width, y_cut + 1))
    im.save(tmp_path, quality=98)


def clear_perimeter_hair_eyelets_only(png_path: str, max_px_area: int = 550):
    im = Image.open(png_path).convert("RGBA")
    rgba = np.array(im, dtype=np.float32)
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3] / 255.0
    h, w = alpha.shape

    ext_u8 = (alpha < 0.05).astype(np.uint8) * 255
    near_ext = np.array(Image.fromarray(ext_u8).filter(ImageFilter.MaxFilter(25))) > 127

    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    chroma = rgb.max(axis=2) - rgb.min(axis=2)

    cand = (alpha > 0.5) & (lum >= 242.0) & (chroma <= 6.0)
    vis = np.zeros((h, w), dtype=bool)
    cleared = np.zeros((h, w), dtype=bool)
    n_cleared = 0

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
        if area < 6 or area > max_px_area:
            continue
        py_arr = np.array(py_list)
        px_arr = np.array(px_list)
        if not bool(near_ext[py_arr, px_arr].any()):
            continue
        p80_lum = float(np.percentile(lum[py_arr, px_arr], 80))
        p30_chr = float(np.percentile(chroma[py_arr, px_arr], 30))
        if p80_lum >= 249.0 and p30_chr <= 4.0:
            cleared[py_arr, px_arr] = True
            n_cleared += 1

    if n_cleared > 0:
        rim_im = Image.fromarray(cleared.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))
        rim = (np.array(rim_im) > 127) & (~cleared) & (alpha > 0.0) & (lum > 120.0) & (chroma <= 16.0)
        alpha[cleared] = 0.0
        rgb[cleared] = np.array([74.0, 59.0, 53.0], dtype=np.float32)
        new_a = np.clip((248.0 - lum) / (248.0 - 70.0), 0.0, 1.0)
        alpha = np.where(rim, np.minimum(alpha, np.power(new_a, 1.15)), alpha)
        rgb = np.where(rim[:, :, None], np.array([74.0, 59.0, 53.0], dtype=np.float32), rgb)

        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
        out[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
        Image.fromarray(out, mode="RGBA").save(png_path, optimize=True)

    return n_cleared


def main():
    tmp_dir = os.path.join(ART_DIR, "scratch", "tmp_busts")
    os.makedirs(tmp_dir, exist_ok=True)

    bust_jobs = [
        ("avatar_ds_v4_1796210402290.jpg", "avatar_DS_sticker.png"),
        ("avatar_cl_v4_1796210439273.jpg", "avatar_CL_sticker.png"),
        ("avatar_km_v4_1796210471149.jpg", "avatar_KM_sticker.png"),
        ("avatar_glm_v4_1796210493917.jpg", "avatar_GLM_sticker.png"),
        ("avatar_sd_v4_1796210360341.jpg", "avatar_SD_sticker.png"),
        ("avatar_gk_v4_1796210528302.jpg", "avatar_GK_sticker.png"),
    ]
    for src_name, dst_name in bust_jobs:
        src = os.path.join(ART_DIR, src_name)
        tmp_src = os.path.join(tmp_dir, src_name)
        prep_bust_touching_bottom(src, tmp_src)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite(tmp_src, dst, is_bust=True)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=480)
        print(f"[BUST] {dst_name:30s} ext={info['ext_pct']:5.1f}% bust={info['bust_sealed']} eyelets={nc:2d}")

    qa_items = [
        "avatar_GP_sticker.png", "avatar_GM_sticker.png", "avatar_QW_sticker.png",
        "avatar_DS_sticker.png", "avatar_CL_sticker.png", "avatar_KM_sticker.png",
        "avatar_GLM_sticker.png", "avatar_SD_sticker.png", "avatar_GK_sticker.png",
        "KM_moonshot_teen.png", "GLM_fox_teen.png", "SD_seedance_teen.png",
        "GK_devil_axe_teen.png", "SCENE_last_supper_silicon.png", "SCENE_qwen_milktea_free.png",
        "SCENE_tibo_reset_62luna.png",
    ]
    cols, rows, cw, ch = 4, 4, 340, 340
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (249, 190, 129, 255))
    for i, fn in enumerate(qa_items):
        r, c = divmod(i, cols)
        im_item = Image.open(os.path.join(SKETCH_DIR, fn)).convert("RGBA")
        sc = min((cw - 24) / im_item.width, (ch - 24) / im_item.height)
        nw, nh = max(1, int(im_item.width * sc)), max(1, int(im_item.height * sc))
        im_r = im_item.resize((nw, nh), Image.Resampling.LANCZOS)
        sheet.alpha_composite(im_r, (c * cw + (cw - nw) // 2, r * ch + (ch - nh) // 2))
    qa_out = os.path.join(ART_DIR, "scratch", "v5_new_assets_amber_qa.png")
    sheet.convert("RGB").save(qa_out)
    print(f"[QA  ] Saved sealed-bust QA sheet -> {qa_out}")


if __name__ == "__main__":
    main()
