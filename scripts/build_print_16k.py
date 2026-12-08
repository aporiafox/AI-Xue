# -*- coding: utf-8 -*-
"""
Print-ready 正 16 开 (185 x 260 mm) PDF generator for 《AI学》 (Vol 1 & Vol 2).
Generates:
  1. 01_AI学_必修第一册_内页_正16开_96P.pdf  (odd/even gutter shift, #FFFDF9 seamless)
  2. 02_AI学_必修第一册_展开封面_正16开_80g书脊5.5mm_含3mm出血.pdf
  3. 03_AI学_必修第二册_内页_正16开_82P.pdf  (odd/even parity fixed + gutter shift)
  4. 04_AI学_必修第二册_展开封面_正16开_80g书脊4.8mm_含3mm出血.pdf
  5. 00_给印厂的工艺说明单.txt

Usage:
  python scripts/build_print_16k.py
  python scripts/build_print_16k.py --spine-v1 5.8 --spine-v2 5.0
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import typst

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOL1_PDF = os.path.join(ROOT, "output", "AI学_必修第一册_上册.pdf")
VOL2_PDF = os.path.join(ROOT, "output", "AI学_必修第二册_下册.pdf")
PRINT_DIR = os.path.join(ROOT, "output", "print_16k")

TRIM_W_MM = 185.0
TRIM_H_MM = 260.0
A4_W_MM = 210.0
A4_H_MM = 297.0
PT_PER_MM = 72.0 / 25.4


def find_exe(names: list[str], fallbacks: list[str]) -> str:
    for n in names:
        p = shutil.which(n)
        if p and os.path.exists(p):
            return p
    for fb in fallbacks:
        if os.path.exists(fb):
            return fb
    raise RuntimeError(f"Executable not found: {names}")


# ============================================================================
# Pure-Python ISO/IEC 18004 QR Code Generator (Version 3-M, 29x29, SVG)
# ============================================================================
def _gf_init():
    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    return exp, log


_GF_EXP, _GF_LOG = _gf_init()


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_gen_poly(nsym: int) -> list[int]:
    g = [1]
    for i in range(nsym):
        nxt = [0] * (len(g) + 1)
        a = _GF_EXP[i]
        for j, c in enumerate(g):
            nxt[j] ^= c
            nxt[j + 1] ^= _gf_mul(c, a)
        g = nxt
    return g


def _rs_encode(data: list[int], nsym: int) -> list[int]:
    gen = _rs_gen_poly(nsym)
    msg = list(data) + [0] * nsym
    for i in range(len(data)):
        coef = msg[i]
        if coef != 0:
            for j in range(1, len(gen)):
                msg[i + j] ^= _gf_mul(gen[j], coef)
    ec = msg[len(data):]
    # Verify full codeword polynomial evaluates to 0 at alpha^0..alpha^(nsym-1)
    full = list(data) + ec
    for k in range(nsym):
        val = 0
        a = _GF_EXP[k]
        for b in full:
            val = _gf_mul(val, a) ^ b
        assert val == 0, f"RS verification failed at root alpha^{k}"
    return ec


def _qr_penalty(m: list[list[int]]) -> int:
    n = len(m)
    score = 0
    # Rule 1: adjacent runs >= 5
    for r in range(n):
        run_c = 1
        for c in range(1, n):
            if m[r][c] == m[r][c - 1]:
                run_c += 1
            else:
                if run_c >= 5:
                    score += 3 + (run_c - 5)
                run_c = 1
        if run_c >= 5:
            score += 3 + (run_c - 5)
    for c in range(n):
        run_r = 1
        for r in range(1, n):
            if m[r][c] == m[r - 1][c]:
                run_r += 1
            else:
                if run_r >= 5:
                    score += 3 + (run_r - 5)
                run_r = 1
        if run_r >= 5:
            score += 3 + (run_r - 5)
    # Rule 2: 2x2 blocks
    for r in range(n - 1):
        for c in range(n - 1):
            v = m[r][c]
            if v == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1]:
                score += 3
    # Rule 3: finder-like 1:1:3:1:1 patterns
    p1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
    p2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
    for r in range(n):
        for c in range(n - 10):
            seg = m[r][c:c + 11]
            if seg == p1 or seg == p2:
                score += 40
    for c in range(n):
        for r in range(n - 10):
            seg = [m[r + k][c] for k in range(11)]
            if seg == p1 or seg == p2:
                score += 40
    # Rule 4: dark ratio
    dark = sum(sum(row) for row in m)
    pct = (dark * 100) // (n * n)
    prev5 = abs(pct - (pct % 5) - 50) // 5
    next5 = abs(pct + (5 - pct % 5) - 50) // 5
    score += min(prev5, next5) * 10
    return score


def _format_bits_15(ec_level_bits: int, mask_id: int) -> int:
    data = (ec_level_bits << 3) | mask_id
    rem = data << 10
    g = 0b10100110111
    for i in range(14, 9, -1):
        if rem & (1 << i):
            rem ^= g << (i - 10)
    return ((data << 10) | rem) ^ 0x5412


def generate_qr_v3m_svg(url_text: str, svg_out: str, quiet: int = 4) -> list[list[int]]:
    raw = url_text.encode("utf-8")
    assert len(raw) <= 42, "URL too long for QR V3-M Byte mode"

    bits: list[int] = []
    def push_bits(val: int, width: int):
        for i in range(width - 1, -1, -1):
            bits.append((val >> i) & 1)

    push_bits(0b0100, 4)          # Byte mode
    push_bits(len(raw), 8)        # Character count (Version 3)
    for b in raw:
        push_bits(b, 8)
    # Terminator up to 4 zero bits
    total_data_bits = 44 * 8
    term = min(4, total_data_bits - len(bits))
    push_bits(0, term)
    while len(bits) % 8 != 0:
        bits.append(0)

    data_bytes = []
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        data_bytes.append(v)

    pad_cycle = [0xEC, 0x11]
    idx = 0
    while len(data_bytes) < 44:
        data_bytes.append(pad_cycle[idx % 2])
        idx += 1

    ec_bytes = _rs_encode(data_bytes, 26)
    codewords = data_bytes + ec_bytes
    assert len(codewords) == 70

    bitstream: list[int] = []
    for cw in codewords:
        for i in range(7, -1, -1):
            bitstream.append((cw >> i) & 1)
    bitstream.extend([0] * 7)  # Version 3 requires 7 remainder bits

    n = 29
    base = [[-1] * n for _ in range(n)]
    func = [[False] * n for _ in range(n)]

    def set_func(r: int, c: int, val: int):
        base[r][c] = val
        func[r][c] = True

    def place_finder(r0: int, c0: int):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < n and 0 <= c < n:
                    if 0 <= dr <= 6 and 0 <= dc <= 6:
                        is_dark = (
                            dr in (0, 6) or dc in (0, 6)
                            or (2 <= dr <= 4 and 2 <= dc <= 4)
                        )
                        set_func(r, c, 1 if is_dark else 0)
                    else:
                        set_func(r, c, 0)

    place_finder(0, 0)
    place_finder(0, n - 7)
    place_finder(n - 7, 0)

    # Alignment pattern at (22, 22) for Version 3
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            is_dark = (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0))
            set_func(22 + dr, 22 + dc, 1 if is_dark else 0)

    # Timing patterns
    for i in range(8, n - 8):
        val = 1 if i % 2 == 0 else 0
        if not func[6][i]:
            set_func(6, i, val)
        if not func[i][6]:
            set_func(i, 6, val)

    # Dark module (4*3 + 9, 8) = (21, 8)
    set_func(21, 8, 1)

    # Reserve format info strips
    for i in range(9):
        if i != 6:
            set_func(8, i, 0)
            set_func(i, 8, 0)
    for i in range(n - 8, n):
        set_func(8, i, 0)
    for i in range(n - 7, n):
        set_func(i, 8, 0)

    # Place data bits in zig-zag order
    b_idx = 0
    c = n - 1
    upward = True
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for dc in (0, -1):
                cc = c + dc
                if not func[r][cc]:
                    base[r][cc] = bitstream[b_idx]
                    b_idx += 1
        c -= 2
        upward = not upward
    assert b_idx == len(bitstream), f"Placed {b_idx}/{len(bitstream)} bits"

    mask_fns = [
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: (r // 2 + c // 3) % 2 == 0,
        lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
        lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
        lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
    ]

    best_score = 10**9
    best_mat = None
    for mask_id, fn in enumerate(mask_fns):
        mat = [row[:] for row in base]
        for r in range(n):
            for c in range(n):
                if not func[r][c] and fn(r, c):
                    mat[r][c] ^= 1
        fmt = _format_bits_15(0b00, mask_id)  # EC Level M = 00
        # Write format bits (MSB 14 down to LSB 0)
        coords1 = [
            (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
        ]
        coords2 = [
            (28, 8), (27, 8), (26, 8), (25, 8), (24, 8), (23, 8), (22, 8),
            (8, 21), (8, 22), (8, 23), (8, 24), (8, 25), (8, 26), (8, 27), (8, 28),
        ]
        for k in range(15):
            bit = (fmt >> (14 - k)) & 1
            r1, c1 = coords1[k]
            r2, c2 = coords2[k]
            mat[r1][c1] = bit
            mat[r2][c2] = bit
        sc = _qr_penalty(mat)
        if sc < best_score:
            best_score = sc
            best_mat = mat

    total = n + 2 * quiet
    rects = []
    for r in range(n):
        for c in range(n):
            if best_mat[r][c] == 1:
                rects.append(f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" shape-rendering="crispEdges">\n'
        f'  <rect width="{total}" height="{total}" fill="#FFFFFF"/>\n'
        f'  <g fill="#181818">\n    ' + "".join(rects) + "\n  </g>\n"
        f"</svg>\n"
    )
    with open(svg_out, "w", encoding="utf-8") as f:
        f.write(svg)
    return best_mat


# ============================================================================
# Ghostscript 16K Interior Scaling with Odd/Even Gutter Shift & #FFFDF9 Fill
# ============================================================================
def build_interior_16k(
    gs_exe: str,
    input_pdfs: list[str],
    out_pdf: str,
    gutter_mm: float,
    tmpdir: str,
    tag: str,
):
    scale = TRIM_H_MM / A4_H_MM  # 260 / 297 = 0.875420875...
    base_tx_mm = (TRIM_W_MM - A4_W_MM * scale) / 2.0  # +0.580808 mm
    tx_odd_pt = (base_tx_mm + gutter_mm) * PT_PER_MM    # right-hand page (1,3,5...) -> shift right
    tx_even_pt = (base_tx_mm - gutter_mm) * PT_PER_MM   # left-hand page (2,4,6...)  -> shift left

    w_pt = TRIM_W_MM * PT_PER_MM
    h_pt = TRIM_H_MM * PT_PER_MM

    ps_path = os.path.join(tmpdir, f"setup_{tag}.ps")
    ps_code = f"""%!PS
<<
  /PageSize [{w_pt:.4f} {h_pt:.4f}]
  /BeginPage {{
    /pgnum exch def
    gsave
      1.0 0.99215686 0.97647059 setrgbcolor
      0 0 {w_pt:.4f} {h_pt:.4f} rectfill
    grestore
    pgnum 2 mod 0 eq {{ {tx_odd_pt:.4f} }} {{ {tx_even_pt:.4f} }} ifelse 0 translate
    {scale:.8f} {scale:.8f} scale
  }}
>> setpagedevice
"""
    with open(ps_path, "w", encoding="ascii") as f:
        f.write(ps_code)

    cmd = [
        gs_exe,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.5",
        "-dPDFSETTINGS=/prepress",
        f"-dDEVICEWIDTHPOINTS={w_pt:.4f}",
        f"-dDEVICEHEIGHTPOINTS={h_pt:.4f}",
        "-dFIXEDMEDIA",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={out_pdf}",
        ps_path,
        *input_pdfs,
    ]
    subprocess.check_call(cmd)


def extract_range(gs_exe: str, src_pdf: str, first_p: int, last_p: int, dst_pdf: str):
    cmd = [
        gs_exe,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.5",
        "-dPDFSETTINGS=/prepress",
        f"-dFirstPage={first_p}",
        f"-dLastPage={last_p}",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={dst_pdf}",
        src_pdf,
    ]
    subprocess.check_call(cmd)


def pdf_info_summary(pdfinfo_exe: str, pdf_path: str) -> tuple[int, str]:
    txt = subprocess.check_output([pdfinfo_exe, pdf_path], text=True, encoding="utf-8", errors="ignore")
    pages = int(re.search(r"Pages:\s*(\d+)", txt).group(1))
    sz_m = re.search(r"Page size:\s*(.+)", txt)
    sz = sz_m.group(1).strip() if sz_m else "?"
    return pages, sz


def main():
    parser = argparse.ArgumentParser(description="Build 16K (185x260mm) print-ready PDFs for 《AI学》.")
    parser.add_argument("--spine-v1", type=float, default=5.5, help="Vol 1 spine width in mm (default 5.5 for 80g 96P)")
    parser.add_argument("--spine-v2", type=float, default=4.8, help="Vol 2 spine width in mm (default 4.8 for 80g 82P)")
    parser.add_argument("--gutter", type=float, default=1.5, help="Inner gutter shift in mm (default 1.5)")
    args = parser.parse_args()

    os.makedirs(PRINT_DIR, exist_ok=True)
    gs_exe = find_exe(["mgs", "gswin64c", "gs"], [os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\mgs.EXE")])
    pdfinfo_exe = find_exe(["pdfinfo"], [os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\pdfinfo.EXE")])

    v1_int_out = os.path.join(PRINT_DIR, "01_AI学_必修第一册_内页_正16开_96P.pdf")
    v1_cov_out = os.path.join(PRINT_DIR, f"02_AI学_必修第一册_展开封面_正16开_80g书脊{args.spine_v1:.1f}mm_含3mm出血.pdf")
    v2_int_out = os.path.join(PRINT_DIR, "03_AI学_必修第二册_内页_正16开_82P.pdf")
    v2_cov_out = os.path.join(PRINT_DIR, f"04_AI学_必修第二册_展开封面_正16开_80g书脊{args.spine_v2:.1f}mm_含3mm出血.pdf")
    spec_out = os.path.join(PRINT_DIR, "00_给印厂的工艺说明单.txt")

    # Clean stale cover files with old spine widths
    for fn in os.listdir(PRINT_DIR):
        if "展开封面" in fn and fn.endswith(".pdf"):
            os.remove(os.path.join(PRINT_DIR, fn))

    with tempfile.TemporaryDirectory(prefix="aixue_16k_") as tmpdir:
        # 1. Generate pure-vector QR SVG in output/print_16k temporarily inside workspace so Typst root resolves cleanly
        qr_rel = "output/print_16k/_qr_github.svg"
        qr_abs = os.path.join(ROOT, qr_rel)
        generate_qr_v3m_svg("https://github.com/aporiafox/AI-Xue", qr_abs, quiet=4)

        # 2. Compile blank A4 page (#FFFDF9) for Vol 2 parity alignment
        blank_typ = os.path.join(tmpdir, "blank_a4.typ")
        blank_pdf = os.path.join(tmpdir, "blank_a4.pdf")
        with open(blank_typ, "w", encoding="utf-8") as f:
            f.write('#set page(paper: "a4", fill: rgb("#FFFDF9"), header: none, footer: none)\n#v(1fr)\n')
        with open(blank_pdf, "wb") as f:
            f.write(typst.compile(blank_typ, root=tmpdir))

        # 3. Extract interior segments & scale to 16K (185x260mm) with gutter compensation
        v1_body_a4 = os.path.join(tmpdir, "v1_2_97.pdf")
        extract_range(gs_exe, VOL1_PDF, 2, 97, v1_body_a4)
        build_interior_16k(gs_exe, [v1_body_a4], v1_int_out, args.gutter, tmpdir, "v1")

        v2_front_a4 = os.path.join(tmpdir, "v2_2_6.pdf")
        v2_main_a4 = os.path.join(tmpdir, "v2_7_81.pdf")
        extract_range(gs_exe, VOL2_PDF, 2, 6, v2_front_a4)
        extract_range(gs_exe, VOL2_PDF, 7, 81, v2_main_a4)
        build_interior_16k(gs_exe, [v2_front_a4, blank_pdf, v2_main_a4, blank_pdf], v2_int_out, args.gutter, tmpdir, "v2")

        # 4. Compile 16K spread covers (pure vector + 3mm bleed)
        cov_typ = os.path.join(ROOT, "template", "print-cover-16k.typ")
        for vol_id, sp, cov_out in [("1", args.spine_v1, v1_cov_out), ("2", args.spine_v2, v2_cov_out)]:
            pdf_bytes = typst.compile(
                cov_typ,
                root=ROOT,
                sys_inputs={
                    "volume": vol_id,
                    "spine": f"{sp:.2f}",
                    "qr_svg": "../" + qr_rel,
                },
            )
            with open(cov_out, "wb") as f:
                f.write(pdf_bytes)

        if os.path.exists(qr_abs):
            os.remove(qr_abs)

    # 5. Write printer spec sheet
    spec_text = f"""《AI学》（必修第一册 · 第二册）正 16 开实体自印工艺说明单
================================================================

1. 印制性质说明
   本套作品为原作者个人原创开源科普读物自印留念（非卖品，不对外销售，无 ISBN 书号）。
   如需核实原创授权，开源仓库位于：https://github.com/aporiafox/AI-Xue

2. 成品规格与工艺参数（共 2 册 1 套）
   - 成品尺寸：正 16 开（185 × 260 mm）
   - 装订方式：无线胶装（左侧装订）
   - 内页用纸：80g 白色双胶纸（注意：不要选纯黄牛皮纸，内页已内置淡暖纸面设计，用白色双胶纸色彩最准），双面全彩高清印制
   - 封面用纸：250g 铜版纸（单面彩色印制 + 覆哑膜，防刮耐磨质感好）

3. 交付文件清单（请印厂直接按以下 4 个文件下版）
   [1] {os.path.basename(v1_int_out)}
       - 96 页（48 张双面），已设为标准正 16 开 185 × 260 mm，已做奇偶页订口偏移补偿。
   [2] {os.path.basename(v1_cov_out)}
       - 三合一展开封面（封底 + 书脊 + 封面），已含四周各 3 mm 出血（含出血总尺寸：{376 + args.spine_v1:.1f} × 266 mm）。
       - 默认书脊厚度：{args.spine_v1:.1f} mm（按 80g 双胶纸 48 张 + 胶层估算）。
   [3] {os.path.basename(v2_int_out)}
       - 82 页（41 张双面），已设为标准正 16 开 185 × 260 mm，已补齐扉页后空白背面与书末偶页，奇偶书眉页码全部朝外。
   [4] {os.path.basename(v2_cov_out)}
       - 三合一展开封面（封底 + 书脊 + 封面），已含四周各 3 mm 出血（含出血总尺寸：{376 + args.spine_v2:.1f} × 266 mm）。
       - 默认书脊厚度：{args.spine_v2:.1f} mm（按 80g 双胶纸 41 张 + 胶层估算）。

4. 下单前请与印厂客服核对
   - 请按贵厂实际 80g 双胶纸测厚确认第一册（48张）与第二册（41张）的书脊毫米数；
   - 若印厂测得书脊厚度与 {args.spine_v1:.1f}mm / {args.spine_v2:.1f}mm 相差超过 0.5mm，可重新运行脚本一键生成新封面：
     python scripts/build_print_16k.py --spine-v1 <上册实测mm> --spine-v2 <下册实测mm>
   - 建议先做 1 套实体打样确认翻页不吃字、色彩还原满意后，再批量印制 15-20 套！
"""
    with open(spec_out, "w", encoding="utf-8") as f:
        f.write(spec_text)

    print("=== Generated 16K Print Pack ===")
    for p in [v1_int_out, v1_cov_out, v2_int_out, v2_cov_out]:
        pages, sz = pdf_info_summary(pdfinfo_exe, p)
        mb = os.path.getsize(p) / 1048576.0
        print(f"  {os.path.basename(p)} | {pages}P | {sz} | {mb:.2f} MB")
    print(f"  {os.path.basename(spec_out)}")


if __name__ == "__main__":
    main()
