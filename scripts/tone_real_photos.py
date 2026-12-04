# -*- coding: utf-8 -*-
"""
将 assets/real_photos/*.jpg 硬件实景照片做温润暖纸降饱和校色，
另存至 assets/real_photos_toned/（严禁修改或覆盖原文件）。
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance

SRC_DIR = Path(r"c:\Users\admin\Desktop\AI学教材\assets\real_photos")
DST_DIR = Path(r"c:\Users\admin\Desktop\AI学教材\assets\real_photos_toned")
DST_DIR.mkdir(parents=True, exist_ok=True)


def tone_photo(src_path: Path, dst_path: Path):
    im = Image.open(src_path).convert("RGB")
    # 1) 温和降低刺眼高饱和冷色（保留硬件指示灯/线缆细节）
    im = ImageEnhance.Color(im).enhance(0.76)
    im = ImageEnhance.Contrast(im).enhance(0.95)
    arr = np.asarray(im, dtype=np.float32)

    # 2) 暗部略抬并偏暖炭灰（避免纯黑砸穿暖纸），高光向 #FFFDF9 微调靠拢
    # R: +3.5, G: +2.0, B: -2.5 (subtle warm archival print curve)
    r = np.clip(arr[:, :, 0] * 0.96 + 10.0, 0, 255)
    g = np.clip(arr[:, :, 1] * 0.955 + 9.0, 0, 253)
    b = np.clip(arr[:, :, 2] * 0.935 + 6.5, 0, 249)
    out = np.stack([r, g, b], axis=-1).astype(np.uint8)
    Image.fromarray(out).save(dst_path, format="JPEG", quality=92, optimize=True)
    print(f"Toned: {src_path.name} -> {dst_path} ({im.size})")


def main():
    files = sorted(SRC_DIR.glob("*.jpg"))
    if not files:
        raise FileNotFoundError(f"No jpg files found in {SRC_DIR}")
    for f in files:
        tone_photo(f, DST_DIR / f.name)


if __name__ == "__main__":
    main()
