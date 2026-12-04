# -*- coding: utf-8 -*-
"""
Process all 14 v7.0 unified 2.0-2.2 head-to-body ZipZipPipe Q-Chibi redraws into assets/characters_v3_sketch/.
"""
import os
import shutil
from PIL import Image
from clean_sketch_matte import clean_crayon_sprite
from process_v5_all_new_assets import prep_bust_touching_bottom, clear_perimeter_hair_eyelets_only
from process_v6_assets import clean_bust_outer_bottom_corners, matte_kimi_preserving_rainbow

ART_DIR = r"C:\Users\admin\.gemini\antigravity\brain\aefc94a2-060b-49ff-a519-d4f2cbc30204"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH_DIR = os.path.join(ROOT, "assets", "characters_v3_sketch")


def main():
    tmp_dir = os.path.join(ART_DIR, "scratch", "tmp_v7_busts")
    os.makedirs(tmp_dir, exist_ok=True)

    # 1. Process 3 Q-Chibi Bust Stickers
    bust_jobs = [
        ("avatar_cl_sticker_v7_q_1796267409031.jpg", "avatar_CL_sticker.png"),
        ("avatar_km_sticker_v7_q_1796267445054.jpg", "avatar_KM_sticker.png"),
        ("avatar_gk_sticker_v7_q_1796267506891.jpg", "avatar_GK_sticker.png"),
    ]
    for src_name, dst_name in bust_jobs:
        src = os.path.join(ART_DIR, src_name)
        tmp_src = os.path.join(tmp_dir, src_name)
        prep_bust_touching_bottom(src, tmp_src)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite(tmp_src, dst, is_bust=True)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=480)
        cc = clean_bust_outer_bottom_corners(dst)
        print(f"[BUST-Q]  {dst_name:28s} ext={info['ext_pct']:5.1f}% eyelets={nc:2d} corner_px={cc}")

    # 2. Process Full-Body Q-Chibi Sheets & Scene Memes
    full_jobs = [
        ("cl_stamp_teen_v7_q_1796267318286.jpg", "CL_stamp_teen.png"),
        ("gk_devil_axe_teen_v7_q_1796267394249.jpg", "GK_devil_axe_teen.png"),
        ("sd_seedance_teen_v7_q_1796267402635.jpg", "SD_seedance_teen.png"),
        ("glm_fox_teen_v7_q_v2_1796267539966.jpg", "GLM_fox_teen.png"),
        ("cl_ban_stamp_gag_v7_q_v2_1796267575073.jpg", "CL_ban_stamp_gag.png"),
        ("meme_context_rot_compact_v7_q_1796267556772.jpg", "MEME_context_rot_compact.png"),
        ("meme_vibe_coding_jenga_v7_q_1796267604618.jpg", "MEME_vibe_coding_jenga.png"),
    ]
    for src_name, dst_name in full_jobs:
        src = os.path.join(ART_DIR, src_name)
        dst = os.path.join(SKETCH_DIR, dst_name)
        info = clean_crayon_sprite(src, dst, is_bust=False)
        nc = clear_perimeter_hair_eyelets_only(dst, max_px_area=520)
        print(f"[FULL-Q]  {dst_name:28s} ext={info['ext_pct']:5.1f}% eyelets={nc:2d}")

    # 3. Kimi Full-Body with Pastel Rainbow Spectrum Beam Preservation
    matte_kimi_preserving_rainbow(
        os.path.join(ART_DIR, "km_moonshot_teen_v7_q_1796267368994.jpg"),
        os.path.join(SKETCH_DIR, "KM_moonshot_teen.png"),
        tmp_dir,
    )
    print("[FULL-Q]  KM_moonshot_teen.png         preserved full rainbow prism beam OK")

    # 4. Da Vinci Q-Chibi Last Supper Tableau -> PNG
    supper_src = os.path.join(ART_DIR, "scene_last_supper_models_v7_q_v2_1796267796506.jpg")
    supper_dst = os.path.join(SKETCH_DIR, "SCENE_last_supper_models.png")
    Image.open(supper_src).convert("RGB").save(supper_dst, optimize=True)
    print("[SCENE-Q] SCENE_last_supper_models.png saved OK")

    # 5. Dual Volume Q-Chibi Covers
    shutil.copy2(
        os.path.join(ART_DIR, "cover_vol1_sketch_v7_q_fix_1796268511964.jpg"),
        os.path.join(SKETCH_DIR, "cover_vol1_sketch.jpg"),
    )
    shutil.copy2(
        os.path.join(ART_DIR, "cover_vol2_sketch_v7_q_fix_1796268693357.jpg"),
        os.path.join(SKETCH_DIR, "cover_vol2_sketch.jpg"),
    )
    print("[COVER-Q] cover_vol1_sketch.jpg & cover_vol2_sketch.jpg updated OK")


if __name__ == "__main__":
    main()
