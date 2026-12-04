"""
Batch-process all generated v3 crayon-sketch illustrations from artifact directory
into assets/characters_v3_sketch/ with clean_crayon_sprite and generate a Peach/Dark
QA contact sheet for visual verification.
"""
import glob
import os
import shutil
from PIL import Image
from clean_sketch_matte import clean_crayon_sprite

ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")


def find_latest(prefix: str):
    cands = sorted(glob.glob(os.path.join(ART_DIR, f"{prefix}_*.jpg")) + glob.glob(os.path.join(ART_DIR, f"{prefix}_*.png")), key=os.path.getmtime)
    return cands[-1] if cands else None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Original 3 ZipZipPipe sketch busts
    orig_busts = [
        (os.path.join(ROOT, "素材", "微信图片_20261202123943_761_2.jpg"), "avatar_GP_sticker.png"),
        (os.path.join(ROOT, "素材", "微信图片_20261202123933_760_2.jpg"), "avatar_GM_sticker.png"),
        (os.path.join(ROOT, "素材", "微信图片_20261202123945_762_2.jpg"), "avatar_QW_sticker.png"),
    ]
    for src, dst_name in orig_busts:
        info = clean_crayon_sprite(src, os.path.join(OUT_DIR, dst_name), is_bust=True)
        print(f"[BUST] {dst_name:28s} ext={info['ext_pct']:5.1f}% pockets={info['pockets_cleared']:2d} bust={info['bust_sealed']}")

    # 2. Generated isolated sprites -> RGBA transparent matte
    sprite_prefixes = [
        ("ds_baby_whale", "DS_baby_whale.png"),
        ("ds_maid_teen", "DS_maid_teen.png"),
        ("ds_not_fat_teen", "DS_not_fat_teen.png"),
        ("ds_thinking_40s", "DS_thinking_40s.png"),
        ("ds_airplane_soul", "DS_airplane_soul.png"),
        ("ds_server_busy", "DS_server_busy.png"),
        ("gp_disclaimer_dragon", "GP_disclaimer_dragon.png"),
        ("gp_coding_rescue", "GP_coding_rescue.png"),
        ("cl_stamp_teen", "CL_stamp_teen.png"),
        ("cl_ban_stamp_gag", "CL_ban_stamp_gag.png"),
        ("gm_applause_chaos", "GM_applause_chaos.png"),
        ("qw_guofeng_teen", "QW_guofeng_teen.png"),
        ("km_moonshot_teen", "KM_moonshot_teen.png"),
        ("sd_seedance_teen", "SD_seedance_teen.png"),
        ("gk_devil_axe_teen", "GK_devil_axe_teen.png"),
        ("glm_fox_teen", "GLM_fox_teen.png"),
        ("tea_party_duo", "tea_party_duo.png"),
        ("meme_literal_squirrel_fish", "MEME_literal_squirrel_fish.png"),
        ("meme_vibe_coding_jenga", "MEME_vibe_coding_jenga.png"),
    ]

    processed_pngs = ["avatar_GP_sticker.png", "avatar_GM_sticker.png", "avatar_QW_sticker.png"]
    for prefix, dst_name in sprite_prefixes:
        src = find_latest(prefix)
        if not src:
            # Try case-insensitive fallback
            all_files = glob.glob(os.path.join(ART_DIR, "*.*"))
            matches = sorted([f for f in all_files if os.path.basename(f).lower().startswith(prefix.lower() + "_")], key=os.path.getmtime)
            src = matches[-1] if matches else None
        if src:
            info = clean_crayon_sprite(src, os.path.join(OUT_DIR, dst_name))
            processed_pngs.append(dst_name)
            print(f"[SPR ] {dst_name:28s} ext={info['ext_pct']:5.1f}% pockets={info['pockets_cleared']:2d} bust={info['bust_sealed']} <- {os.path.basename(src)}")
        else:
            print(f"[MISS] {dst_name}")

    # 3. Cover illustrations (keep warm #FFFDF6 cream background or clean blend onto #FFFDF6)
    for cov_prefix, cov_dst in [("cover_vol1_sketch", "cover_vol1_sketch.jpg"), ("cover_vol2_sketch", "cover_vol2_sketch.jpg")]:
        all_files = glob.glob(os.path.join(ART_DIR, "*.*"))
        matches = sorted([f for f in all_files if os.path.basename(f).lower().startswith(cov_prefix.lower())], key=os.path.getmtime)
        if matches:
            im = Image.open(matches[-1]).convert("RGB")
            # Harmonize near-white exterior paper softly to #FFFDF6 so it melts 100% invisibly into cover #FFFDF6!
            import numpy as np
            arr = np.array(im, dtype=np.float32)
            lum = arr.mean(axis=2)
            chr_v = arr.max(axis=2) - arr.min(axis=2)
            paper_w = np.clip((lum - 238.0) / 14.0, 0.0, 1.0) * np.clip((10.0 - chr_v) / 8.0, 0.0, 1.0)
            target_paper = np.array([255.0, 253.0, 246.0], dtype=np.float32)
            arr = (1.0 - paper_w[:, :, None]) * arr + paper_w[:, :, None] * target_paper
            Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8)).save(os.path.join(OUT_DIR, cov_dst), quality=95)
            print(f"[COV ] {cov_dst:28s} <- {os.path.basename(matches[-1])}")
        else:
            print(f"[MISS] {cov_dst}")

    # 4. Build a 5x5 QA contact sheet on warm peach (#F8DBBA) to inspect unified art style & zero white triangles
    cols = 5
    rows = (len(processed_pngs) + cols - 1) // cols
    cell_w, cell_h = 320, 320
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (248, 219, 186, 255))
    for idx, fname in enumerate(processed_pngs):
        r, c = divmod(idx, cols)
        im = Image.open(os.path.join(OUT_DIR, fname)).convert("RGBA")
        scale = min((cell_w - 24) / im.width, (cell_h - 24) / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = c * cell_w + (cell_w - nw) // 2
        oy = r * cell_h + (cell_h - nh) // 2
        sheet.alpha_composite(im_r, (ox, oy))

    qa_sheet_path = os.path.join(ART_DIR, "scratch", "all_v3_sprites_qa.png")
    os.makedirs(os.path.dirname(qa_sheet_path), exist_ok=True)
    sheet.convert("RGB").save(qa_sheet_path)
    print(f"[QA  ] Saved {len(processed_pngs)}-sprite contact sheet -> {qa_sheet_path}")


if __name__ == "__main__":
    main()
