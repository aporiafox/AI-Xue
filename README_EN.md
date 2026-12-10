# Foundations of AI (《AI学》 / AI-Xue) — High-School AI Literacy Textbook

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="https://aporiafox.github.io/AI-Xue/?lang=en">Interactive Preview & Math Labs</a> · <a href="https://github.com/aporiafox/AI-Xue/releases/latest/download/Foundations-of-AI-Vol2-EN.pdf">Download English PDF (v1.1.2)</a> · <a href="https://github.com/aporiafox/AI-Xue/releases/latest">All Releases</a> · <a href="https://github.com/aporiafox/AI-Xue/discussions">Discussions</a>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/aporiafox/AI-Xue?style=flat-square&color=8C5E22&label=Stars" alt="GitHub Stars" />
  <img src="https://img.shields.io/github/downloads/aporiafox/AI-Xue/total?style=flat-square&color=2C6485&label=PDF%20Downloads" alt="PDF Downloads" />
  <img src="https://img.shields.io/badge/Version-v1.1.2-8C5E22?style=flat-square" alt="Version v1.1.2" />
  <img src="https://img.shields.io/badge/English%20Edition-Vol%202%20(71p%20Self--Contained)-2C6485?style=flat-square" alt="English Vol 2 71p" />
  <img src="https://img.shields.io/badge/Text-CC%20BY--NC--SA%204.0-4E8B63?style=flat-square" alt="CC BY-NC-SA 4.0" />
  <img src="https://img.shields.io/badge/Theme%20%26%20Scripts-MIT-5B6B7A?style=flat-square" alt="MIT License" />
  <img src="https://img.shields.io/badge/Built%20with-Typst-239DAD?style=flat-square" alt="Built with Typst" />
</p>

<p align="center">
  <img src="assets/preview/cover_showcase.jpg" width="92%" alt="AI-Xue Volume 1 & Volume 2 Covers" />
</p>

> **Lead Author & Editor**: Jiankun Gao ([@aporiafox](https://github.com/aporiafox))  
> **Release**: v1.1.2 (December 2026) · **Languages**: **English** (Vol. 2 *Foundations of AI*, 71p self-contained) & **Simplified Chinese** (Full Vol. 1 + Vol. 2, 178p)  
> **Split Licensing**: Textbook prose & artwork are free to read, print, and adapt non-commercially under **[CC BY-NC-SA 4.0](LICENSE)**; Typst themes & Python scripts are open-source under the **[MIT License](LICENSE-MIT)**

---

## Overview

**Foundations of AI** is the standalone English mathematical volume (Vol. 2) from the **AI-Xue (《AI学》)** textbook project. Volume 1 is a Chinese-only cultural and historical companion (not planned for translation); this English mathematical edition stands completely on its own with no prior reading required. Instead of vague metaphors or multivariable calculus, it derives **20 quantitative bounds (11 numbered micro-theorems and 9 engineering criteria)** under explicit simplifying assumptions using only high-school vectors, logarithms, set intersections, and binomial probability.

| Edition / Volume | Pages | Language & Prior Vol. 1 Needed? | Core Topics |
|---|---|---|---|
| **Foundations of AI · Vol. 2** | **71 pages** | **English** · **No (Self-Contained)** | **All 20 quantitative bounds (11 micro-theorems + 9 criteria)**: chord-length identity, $O(L^2 d)$ causal attention & MLA KV-cache, Softmax temperature, scaling laws & Roofline bandwidth wall, sycophancy reversal ($r > \Delta_Q$), 3-model voting trap ($0 < p < 0.5$), pooling order loss, least-privilege sandboxes, $2^{-k}$ watermarks, and net rework bounds |
| **《AI学》Vol. 1 (上册)** | **97 pages** | **Simplified Chinese** · Intro | Transformer phylogeny (2017–2026), wrapper vs. base-model probing, 5-model stylistic fingerprints, MoE sparse routing, lost-in-the-middle decay, tokenization tax, audio-video DiT, agent sandboxing, and AI authorship |
| **《AI学》Vol. 2 (下册)** | **81 pages** | **Simplified Chinese** · Optional | Original Chinese edition of the 20 mathematical micro-theorems, engineering criteria, hands-on labs, and worked solutions |

- **26 redrawn English figures** (`assets/diagrams_en/`) in the English Volume 2 (out of 89 figures in the full Chinese suite, including a panoramic 1+12 model genealogy foldout).
- All print-grade **300 DPI PDFs** are compressed to **5–11 MB** (`5.19 MB` for Vol. 2 EN; `10.73 MB` / `5.85 MB` for Vol. 1 / Vol. 2 ZH).
- Includes an **[Interactive Micro-Theorem Web Lab](https://aporiafox.github.io/AI-Xue/?lang=en)** (pure HTML/JS/SVG, EN/ZH switchable) to test 5 core bounds live in your browser: the 3-model voting trap, sycophancy balance, Softmax temperature dice, quadratic attention vs. MLA compression, and the human-AI net time-saving threshold.

---

## Inside the Pages

**Foundations of AI · Volume 2 (English Edition · 71 Pages, Self-Contained)**

<p align="center">
  <img src="assets/preview/vol2_en_spreads.jpg" width="92%" alt="Foundations of AI Volume 2 English Sample Pages" />
</p>

**Original Chinese Volume 1 & Volume 2 Highlights**

<p align="center">
  <img src="assets/preview/vol1_spreads.jpg" width="92%" alt="AI-Xue Volume 1 Chinese Sample Pages" />
</p>

<p align="center">
  <img src="assets/preview/vol2_spreads.jpg" width="92%" alt="AI-Xue Volume 2 Chinese Sample Pages" />
</p>

---

## Download PDFs & Build from Source

- **Direct Download**: Grab all 3 print-ready 300 DPI PDFs from **[GitHub Releases v1.1.2](https://github.com/aporiafox/AI-Xue/releases/latest)**:
  - [`Foundations-of-AI-Vol2-EN.pdf`](https://github.com/aporiafox/AI-Xue/releases/latest/download/Foundations-of-AI-Vol2-EN.pdf) — **English Vol. 2** (`5.19 MB`, 71 pages, self-contained; local build: `output/AI-Xue-Vol2-EN.pdf`)
  - `AI-Xue-Vol1.pdf` — Chinese Vol. 1 (`10.73 MB`, 97 pages; local build: `output/AI学_必修第一册_上册.pdf`)
  - `AI-Xue-Vol2.pdf` — Chinese Vol. 2 (`5.85 MB`, 81 pages; local build: `output/AI学_必修第二册_下册.pdf`)
- **Reproduce Locally (Typst + Python)**:
  ```powershell
  pip install typst matplotlib pillow numpy
  python scripts/build_vol2_en.py    # Build English Vol. 2 -> output/AI-Xue-Vol2-EN.pdf
  python scripts/build_fast.py       # Fast compile Chinese Vol. 1 & 2 into output/
  python scripts/build_release.py    # 300 DPI Ghostscript-compressed Chinese PDFs
  python scripts/build_print_16k.py  # Print-ready 16K (185x260mm) paperback bundle
  ```
- **Reuse the MIT-Licensed Typst Textbook Themes**: [`template/textbook-theme-en.typ`](template/textbook-theme-en.typ) (English A4) and [`template/textbook-theme.typ`](template/textbook-theme.typ) (Chinese).

---

## Split Licensing & Editorial Transparency

1. **Textbook Content ([CC BY-NC-SA 4.0](LICENSE))**: Text, figures, and compiled PDFs are free to read, print for classrooms, and adapt non-commercially with attribution to **高健坤 (Jiankun Gao / @aporiafox)** (*not* OSI open-source due to the NonCommercial term; commercial use requires written permission).
2. **Templates & Scripts ([MIT License](LICENSE-MIT))**: [`template/`](template/) and [`scripts/`](scripts/) are open-source under MIT (compiled PDFs generated from them still contain CC BY-NC-SA 4.0 textbook content).
3. **Editorial Transparency**: All curriculum architecture, all 20 derivations, 33 worked solutions, prose editing, and final sign-off are authored and verified by the human lead author. External LLMs (Gemini, Claude, ChatGPT/Codex, DeepSeek, Kimi, Qwen, and GLM) assisted solely with non-authorial consistency cross-checks, plotting drafts, and copy-editing (documented in [NOTICE](NOTICE)).

## Acknowledgments
- Character guide illustrations pay tribute to Bilibili creator **ZipZipPipe (胖次狐)** (*《大AI和小AI们》*) and the **`ai-chan-sheets`** community.

## Citation & Archival
- Machine-readable citation metadata is in [CITATION.cff](CITATION.cff). Permanent CERN Zenodo archival DOI (all versions): [`10.5281/zenodo.24973355`](https://doi.org/10.5281/zenodo.24973355).

---

## Maintenance Status

`v1.1.2` ships the self-contained English Volume 2 (*Foundations of AI*). As a full-time student, the author does not plan active ongoing maintenance or rapid issue turnaround. Open discussion, reading notes, and forks are welcome in **[GitHub Discussions](https://github.com/aporiafox/AI-Xue/discussions)**; for typos, formula errata, or build issues, please file them in **[GitHub Issues](https://github.com/aporiafox/AI-Xue/issues)** (batched fixes may be published occasionally), or fork and adapt the MIT-licensed Typst template freely.

<details>
<summary>📈 Star History</summary>
<p align="center">
  <a href="https://star-history.com/#aporiafox/AI-Xue&Date">
    <img src="https://api.star-history.com/svg?repos=aporiafox/AI-Xue&type=Date" width="82%" alt="Star History Chart" />
  </a>
</p>
</details>
