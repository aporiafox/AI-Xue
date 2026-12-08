# AI-Xue (《AI学》) — An Open-Source High-School AI Literacy Textbook (Vol. 1 & Vol. 2)

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="https://aporiafox.github.io/AI-Xue/?lang=en">Interactive Preview & Math Labs</a> · <a href="https://github.com/aporiafox/AI-Xue/releases/latest">Download PDFs (v1.0.0)</a> · <a href="https://github.com/aporiafox/AI-Xue/discussions">Discussions</a>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/aporiafox/AI-Xue?style=flat-square&color=8C5E22&label=Stars" alt="GitHub Stars" />
  <img src="https://img.shields.io/github/downloads/aporiafox/AI-Xue/total?style=flat-square&color=2C6485&label=PDF%20Downloads" alt="PDF Downloads" />
  <img src="https://img.shields.io/badge/Version-v1.0.0-8C5E22?style=flat-square" alt="Version v1.0.0" />
  <img src="https://img.shields.io/badge/Pages-178%20Pages%20(Vol%201%20%2B%20Vol%202)-2C6485?style=flat-square" alt="178 Pages" />
  <img src="https://img.shields.io/badge/Content%20License-CC%20BY--NC--SA%204.0-4E8B63?style=flat-square" alt="CC BY-NC-SA 4.0" />
  <img src="https://img.shields.io/badge/Template%20License-MIT-5B6B7A?style=flat-square" alt="MIT License" />
  <img src="https://img.shields.io/badge/Built%20with-Typst-239DAD?style=flat-square" alt="Built with Typst" />
</p>

<p align="center">
  <img src="assets/preview/cover_showcase.jpg" width="92%" alt="AI-Xue Volume 1 & Volume 2 Covers" />
</p>

> **Author & Lead Editor**: Jiankun Gao ([@aporiafox](https://github.com/aporiafox))  
> **Release**: 1st Experimental Edition (v1.0.0, December 2026) · **Language**: Simplified Chinese (Textbook) / English Overview & Interactive Browser Labs  
> **Dual License**: Textbook content & illustrations under **[CC BY-NC-SA 4.0](LICENSE)**; Typst layout theme & Python diagram scripts under **[MIT License](LICENSE-MIT)**

---

## Overview

**AI-Xue (《AI学》)** is a two-volume, 178-page open-source textbook designed for high-school students and curious beginners. Instead of offering superficial "prompt tricks" or jumping straight into multivariable calculus, it bridges the gap through **illustrated LLM intuition (Volume 1)** and **20 rigorous micro-theorems proved strictly with high-school math (Volume 2)**.

| Volume | Pages | Theme & Focus | Core Topics |
|---|---|---|---|
| **Volume 1 (上册)** | **97 pages** | *Warm Amber Gold* · Ecosystem, Rhetoric & Collaboration | Transformer phylogeny (2017–2026), wrapper vs. base-model probing ("shell-core peeling"), 5-model stylistic fingerprints, MoE sparse activation, lost-in-the-middle context decay, tokenization tax, audio-video DiT, agent sandboxing, and AI authorship ("Sample #0" legal case study) |
| **Volume 2 (下册)** | **81 pages** | *Rational Blue* · First-Principles High-School Math | **20 micro-theorems & engineering bounds** using only vectors, logs/exponentials, set intersections, and binomial probability: cosine-chord identity, $O(L^2 d)$ attention & MLA KV-cache, Softmax temperature scaling, scaling laws & Roofline bandwidth wall, sycophancy reversal ($r > \Delta_Q$), 3-model majority voting trap ($p < 0.5$), pooling order loss, least-privilege intersection, green-list watermarking ($2^{-k}$), and net human-AI time-saving threshold |

- **89 numbered figures & diagrams** (including 31 custom single-panel Matplotlib technical plots and a panoramic *Last Supper*-style 1+12 model genealogy illustration).
- Both print-grade **300 DPI PDFs** are optimized to **~10 MB** (`10.73 MB` for Vol. 1; `5.85 MB` for Vol. 2) for instant sharing and classroom printing.
- Includes an **[Interactive Micro-Theorem Web Lab](https://aporiafox.github.io/AI-Xue/?lang=en)** (pure HTML/JS/SVG, EN/ZH switchable) where readers can play with 5 core bounds directly in the browser: the 3-model voting trap, sycophancy reversal balance, Softmax temperature dice, quadratic attention vs. MLA compression, and the human-AI net time-saving threshold.

---

## Inside the Pages

**Volume 1**: Technical phylogeny, 1+12 model genealogy panorama, stylistic fingerprints, and character atlas

<p align="center">
  <img src="assets/preview/vol1_spreads.jpg" width="92%" alt="AI-Xue Volume 1 Sample Pages" />
</p>

**Volume 2**: Explaining modern LLM limits via high-school vectors, probability, and inequalities

<p align="center">
  <img src="assets/preview/vol2_spreads.jpg" width="92%" alt="AI-Xue Volume 2 Sample Pages" />
</p>

---

## Download PDFs & Build from Source

- **Direct Download**: Grab both print-ready PDFs from **[GitHub Releases v1.0.0](https://github.com/aporiafox/AI-Xue/releases/latest)**.
- **Reproduce Locally (Typst + Python)**:
  ```powershell
  pip install typst matplotlib pillow numpy
  python scripts/build_fast.py       # Fast compile (~2-3s) into output/
  python scripts/build_release.py    # 300 DPI Ghostscript-compressed release PDFs
  python scripts/build_print_16k.py  # Print-ready 16K (185x260mm) paperback bundle with spine & QR
  ```
- **Reuse the Typst Textbook Theme (MIT)**: Check out [`template/renjiao-theme.typ`](template/renjiao-theme.typ) for margin annotations, notched theorem boxes, custom SVG section badges, and split half-column layouts.

---

## Licensing, Transparency & Acknowledgments

1. **Content ([CC BY-NC-SA 4.0](LICENSE))**: Free to download, print for classrooms, and share non-commercially with attribution to **高健坤 (Jiankun Gao / @aporiafox)**. Commercial sale or redistribution is prohibited without written permission.
2. **Templates & Scripts ([MIT License](LICENSE-MIT))**: [`template/`](template/) and [`scripts/`](scripts/) are completely MIT-licensed for open reuse.
3. **Human-AI Collaboration Disclosure**: All curriculum architecture, all 20 mathematical derivations, 33 exercise solutions, prose editing, and final sign-off are authored and verified line-by-line by the human lead author. During drafting and QA, Gemini, Claude, ChatGPT/Codex, DeepSeek, Kimi, Qwen, and GLM assisted with fact-checking, plotting code, and cross-review (non-authorial, documented in [NOTICE](NOTICE)).
4. **Character Inspiration**: Illustrated mascot guides pay tribute to Bilibili creator **ZipZipPipe (胖次狐)** (*《大AI和小AI们》*) and the open-source **`ai-chan-sheets`** community.

---

## Maintenance Status

`v1.0.0` is a complete, finalized release. As a full-time student, the author does not plan active ongoing maintenance or rapid issue turnaround. Open discussion, reading notes, and forks are welcome in **[GitHub Discussions](https://github.com/aporiafox/AI-Xue/discussions)**; for typos, formula errata, or build issues, please file them in **[GitHub Issues](https://github.com/aporiafox/AI-Xue/issues)** (batched fixes may be published occasionally), or fork and adapt the MIT-licensed Typst template freely.

<details>
<summary>📈 Star History</summary>
<p align="center">
  <a href="https://star-history.com/#aporiafox/AI-Xue&Date">
    <img src="https://api.star-history.com/svg?repos=aporiafox/AI-Xue&type=Date" width="82%" alt="Star History Chart" />
  </a>
</p>
</details>
