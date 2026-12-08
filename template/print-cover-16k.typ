// ============================================================================
// 《AI学》正 16 开（185 x 260 mm）实体无线胶装三合一展开封面模板（含 3mm 四周出血）
// 参数（通过 typst sys.inputs 传入）：
//   volume: "1" | "2"
//   spine:  书脊厚度毫米数值字符串（如 "5.5" 或 "4.8"）
//   qr_svg: GitHub 仓库纯矢量 QR 码 SVG 路径（相对 ROOT 或本模板）
// ============================================================================

#let vol-num = sys.inputs.at("volume", default: "1")
#let spine-mm = float(sys.inputs.at("spine", default: "5.5"))
#let qr-path = sys.inputs.at("qr_svg", default: "../output/print_16k/_qr_github.svg")

#let is-blue = (vol-num == "2")
#let trim-w = 185mm
#let trim-h = 260mm
#let bleed = 3mm
#let spine-w = spine-mm * 1mm
#let total-w = 2 * bleed + 2 * trim-w + spine-w
#let total-h = 2 * bleed + trim-h

#let f-serif   = ("Times New Roman", "SimSun", "STSong")
#let f-display = ("STZhongsong", "SimSun")
#let f-sans    = ("SimHei", "Microsoft YaHei")
#let f-kai     = ("STKaiti", "SimKai")
#let f-mono    = ("Consolas", "Times New Roman")

#let banner-color   = if is-blue { rgb("#3B789E") } else { rgb("#C88E3B") }
#let sub-band-color = if is-blue { rgb("#23506D") } else { rgb("#8C5E22") }
#let motif-color    = if is-blue { rgb("#2C6485").transparentize(82%) } else { rgb("#8C5E22").transparentize(82%) }
#let motif-soft     = if is-blue { rgb("#2C6485").transparentize(89%) } else { rgb("#8C5E22").transparentize(89%) }
#let frame-color    = if is-blue { rgb("#2C6485").transparentize(58%) } else { rgb("#8C5E22").transparentize(58%) }
#let c-muted        = rgb("#6B645B")

#let subtitle = if is-blue {
  "底层机制 · 数理模型 · 伦理博弈"
} else {
  "模型演进 · 生成修辞 · 交互通识"
}
#let tagline = if is-blue {
  "从高维词向量几何、注意力二次方算力墙到智能体权限沙箱，运用高中初等数学算清人工智能的原理边界。"
} else {
  "沿技术脉络、生成修辞与理性协作三条线索，系统认识当代主流人工智能。"
}
#let vol-text = if is-blue { "第二册" } else { "第一册" }
#let cover-img = if is-blue {
  "../assets/characters_v3_sketch/cover_vol2_sketch.jpg"
} else {
  "../assets/characters_v3_sketch/cover_vol1_sketch.jpg"
}

// 竖排汉字辅助函数（每字一行，居中对齐于窄书脊）
#let vertical-chars(chars, size: 7pt, font: f-sans, fill: rgb("#2A2622"), weight: "regular", gap: 1.8pt) = {
  set par(leading: gap, justify: false)
  stack(
    dir: ttb,
    spacing: gap,
    ..chars.clusters().map(ch => align(center, text(font: font, size: size, fill: fill, weight: weight)[#ch]))
  )
}

#set page(
  width: total-w,
  height: total-h,
  margin: 0pt,
  header: none,
  footer: none,
  fill: rgb("#FFFDF6"),
)

// 1. 满宽贯通顶部学科识别条（含上出血 3mm + 净区 4.0mm）
#place(top + left)[
  #rect(width: total-w, height: bleed + 4.0mm, fill: sub-band-color)
]

// 2. 满宽贯通底部色带（净区 12.5mm + 下出血 3mm）
#place(bottom + left)[
  #rect(width: total-w, height: 12.5mm + bleed, fill: sub-band-color)
]

// 仅在出血区边缘保留 2mm 极细书脊折痕参考线（切净后完全不可见）
#for sx in (bleed + trim-w, bleed + trim-w + spine-w) [
  #place(top + left, dx: sx, dy: 0mm)[
    #line(start: (0pt, 0pt), end: (0pt, 2.2mm), stroke: 0.35pt + white.transparentize(35%))
  ]
  #place(bottom + left, dx: sx, dy: 0mm)[
    #line(start: (0pt, 0pt), end: (0pt, -2.2mm), stroke: 0.35pt + white.transparentize(35%))
  ]
]

// ============================================================================
// 左半部分：极简留白封底（净区 x=[3mm, 188mm], y=[3mm, 263mm]）
// ============================================================================
#place(top + left, dx: bleed, dy: bleed)[
  #box(width: trim-w, height: trim-h)[
    // 封底古典双细框压线（与正面呼应，中上部大面积干净留白）
    #place(top + left, dx: 6.6mm, dy: 7.4mm)[
      #rect(width: trim-w - 13.2mm, height: trim-h - 14.8mm, stroke: 0.5pt + frame-color, radius: 1.5pt)
    ]
    #place(top + left, dx: 8.0mm, dy: 8.8mm)[
      #rect(width: trim-w - 16.0mm, height: trim-h - 17.6mm, stroke: 0.25pt + motif-color, radius: 1pt)
    ]

    // 封底右下角：仿教材条码位 —— GitHub 仓库纯矢量二维码 + 非卖品开源声明
    #place(bottom + right, dx: -13mm, dy: -18mm)[
      #box(
        width: 66mm,
        height: 25mm,
        fill: white,
        stroke: 0.55pt + frame-color,
        radius: 2pt,
        inset: (x: 3mm, y: 2.5mm),
      )[
        #grid(
          columns: (20mm, 1fr),
          column-gutter: 3.2mm,
          align: horizon,
          box(width: 20mm, height: 20mm, fill: white)[
            #image(qr-path, width: 20mm, height: 20mm, fit: "contain")
          ],
          [
            #set par(leading: 0.52em, justify: false)
            #text(font: f-sans, size: 7.9pt, weight: "bold", fill: rgb("#1E1E1E"))[开源通识实验本 · 非卖品]
            #v(3pt)
            #text(font: f-serif, size: 7.0pt, fill: c-muted)[内容 CC BY-NC-SA 4.0 · 模板 MIT]
            #v(2.5pt)
            #text(font: f-mono, size: 6.4pt, fill: sub-band-color)[github.com/aporiafox/AI-Xue]
          ],
        )
      ]
    ]
  ]
]

// ============================================================================
// 中间部分：经典教材竖排书脊（净区 x=[188mm, 188mm + spine_w]）
// ============================================================================
#place(top + left, dx: bleed + trim-w, dy: bleed)[
  #box(width: spine-w, height: trim-h)[
    // 主书脊文字（避开顶部 4mm 识别条与底部 12.5mm 底栏）
    #place(top + center, dy: 14mm)[
      #vertical-chars("普通高中教科书", size: 5.8pt, font: f-sans, fill: c-muted, gap: 1.6pt)
    ]

    #place(horizon + center, dy: -6mm)[
      #stack(
        dir: ttb,
        spacing: 2.0pt,
        align(center, text(font: f-sans, size: 7.2pt, weight: "bold", fill: rgb("#181818"))[AI]),
        align(center, text(font: f-display, size: 8.2pt, weight: "bold", fill: rgb("#181818"))[学]),
        v(6mm),
        vertical-chars("必修", size: 6.8pt, font: f-sans, fill: sub-band-color, weight: "bold", gap: 2.0pt),
        v(5mm),
        vertical-chars(vol-text, size: 6.8pt, font: f-sans, fill: rgb("#23211F"), weight: "bold", gap: 1.8pt),
      )
    ]

    // 书脊底部色带内的白色极简标记
    #place(bottom + center, dy: -3.2mm)[
      #text(font: f-sans, size: 6.0pt, weight: "bold", fill: white)[开源]
    ]
  ]
]

// ============================================================================
// 右半部分：正 16 开正面封面（净区 x=[188mm + spine_w, 373mm + spine_w]）
// ============================================================================
#place(top + left, dx: bleed + trim-w + spine-w, dy: bleed)[
  #box(width: trim-w, height: trim-h, clip: true)[
    // 几何母题底纹
    #if is-blue [
      #place(top + left, dx: 15.8mm, dy: 80.5mm)[
        #line(length: 153.4mm, stroke: 0.55pt + motif-soft)
      ]
      #place(top + left, dx: 92.5mm, dy: 59.5mm)[
        #line(start: (0pt, 0pt), end: (0pt, 84mm), stroke: 0.55pt + motif-soft)
      ]
      #place(top + left, dx: 116mm, dy: 45.5mm)[
        #circle(radius: 30mm, stroke: (paint: motif-color, thickness: 0.7pt, dash: "dashed"))
      ]
      #place(top + left, dx: 128.5mm, dy: 58mm)[
        #circle(radius: 17.5mm, stroke: 0.45pt + motif-soft)
      ]
      #place(top + left, dx: 146mm, dy: 75.5mm)[
        #line(start: (0pt, 0pt), end: (-19.5mm, -23mm), stroke: 0.75pt + motif-color)
        #line(start: (0pt, 0pt), end: (-26.5mm, 12.5mm), stroke: 0.75pt + motif-color)
        #line(start: (-19.5mm, -23mm), end: (-26.5mm, 12.5mm), stroke: (paint: frame-color, thickness: 0.6pt, dash: "dotted"))
      ]
    ] else [
      #place(top + left, dx: 15.8mm, dy: 80.5mm)[
        #line(length: 153.4mm, stroke: 0.55pt + motif-soft)
      ]
      #for (i, xp) in (23mm, 47.5mm, 72mm, 96.5mm, 121mm, 145.5mm, 162mm).enumerate() [
        #place(top + left, dx: xp, dy: 79.2mm)[
          #line(start: (0pt, 0pt), end: (0pt, if calc.rem(i, 2) == 0 { 3.5mm } else { 2.1mm }), stroke: 0.55pt + motif-color)
        ]
      ]
      #place(top + left, dx: 107.5mm, dy: 49mm)[
        #circle(radius: 26.5mm, stroke: (paint: motif-soft, thickness: 0.6pt, dash: "dashed"))
      ]
      #place(top + left, dx: 15.8mm, dy: 80.5mm)[
        #curve(
          stroke: 0.7pt + motif-color,
          curve.move((12.3mm, 0mm)),
          curve.cubic((33.5mm, -23mm), (79.2mm, -23mm), (103.8mm, 0mm)),
        )
      ]
      #place(top + left, dx: 15.8mm, dy: 80.5mm)[
        #curve(
          stroke: 0.55pt + motif-soft,
          curve.move((38.7mm, 0mm)),
          curve.cubic((65.1mm, 19.3mm), (107.4mm, 19.3mm), (135.5mm, 0mm)),
        )
      ]
    ]

    // 中下部：群像插图置于内框线内（不遮断古典双细框，不压几何母题弧线）
    #place(bottom + center, dy: -13.5mm)[
      #box(width: 167mm, height: 126mm, clip: true)[
        #image(cover-img, width: 167mm, height: 126mm, fit: "contain")
      ]
    ]

    // 古典双细框压线（置于插图上方，确保四边线条完整不断裂）
    #place(top + left, dx: 6.6mm, dy: 7.4mm)[
      #rect(width: trim-w - 13.2mm, height: trim-h - 14.8mm, stroke: 0.5pt + frame-color, radius: 1.5pt)
    ]
    #place(top + left, dx: 8.0mm, dy: 8.8mm)[
      #rect(width: trim-w - 16.0mm, height: trim-h - 17.6mm, stroke: 0.25pt + motif-color, radius: 1pt)
    ]

    // 上半区：左上铭牌与副标 + 右上色块书名牌
    #place(top + left, dy: 4.0mm)[
      #grid(
        columns: (107.5mm, 77.5mm),
        box(
          width: 107.5mm,
          height: 86mm,
          inset: (top: 10.5mm, left: 15.8mm, right: 8.5mm),
        )[
          #box(
            stroke: 0.7pt + sub-band-color,
            radius: 1.5pt,
            fill: white,
            inset: (x: 6pt, y: 4pt),
          )[
            #grid(
              columns: (auto, auto),
              column-gutter: 5pt,
              align: horizon,
              box(width: 9.8pt, height: 9.8pt, fill: sub-band-color, radius: 1.3pt)[
                #align(center + horizon, text(font: f-sans, size: 6.2pt, fill: white, weight: "bold")[教])
              ],
              [
                #text(font: f-sans, size: 9.2pt, fill: rgb("#1E1E1E"), weight: "bold", tracking: 1pt)[普通高中教科书]
                #h(2.5pt)
                #text(font: f-kai, size: 7.2pt, fill: c-muted)[（通识实验本）]
              ],
            )
          ]

          #v(7.8mm)
          #text(font: f-sans, size: 7.2pt, fill: sub-band-color, tracking: 1.4pt)[ARTIFICIAL INTELLIGENCE]
          #v(2.6mm)
          #text(font: f-display, size: 13.6pt, fill: rgb("#231F1A"), weight: "bold")[#subtitle]
          #v(3mm)
          #line(length: 68mm, stroke: 0.6pt + banner-color)
          #v(3mm)
          #set text(font: f-kai, size: 8.5pt, fill: rgb("#4E453B"))
          #set par(leading: 0.90em)
          #tagline
        ],

        box(
          width: 77.5mm,
          height: 86mm,
          inset: (top: 0mm, left: 7mm, right: 14mm),
        )[
          #box(
            width: 56.5mm,
            fill: banner-color,
            inset: (top: 8.8mm, bottom: 6.2mm, x: 4.4mm),
            radius: (bottom: 3pt),
          )[
            #box(
              width: 100%,
              fill: white,
              inset: (top: 6.4mm, bottom: 5.8mm, x: 3.5mm),
            )[
              #align(center)[
                #text(font: f-display, size: 28pt, weight: "bold", fill: rgb("#161616"), tracking: 2.5pt)[AI学]
                #v(2.8mm)
                #line(length: 30mm, stroke: 0.55pt + banner-color)
                #v(3mm)
                #text(font: f-sans, size: 10.6pt, fill: rgb("#333333"), tracking: 1.8pt)[必　修]
              ]
            ]
            #v(3.5mm)
            #align(center)[
              #text(font: f-sans, size: 11.8pt, fill: white, weight: "bold", tracking: 1.8pt)[#vol-text]
            ]
          ]
        ],
      )
    ]

    // 底部底栏内文字（精确落在底部色带内）
    #place(bottom + left)[
      #box(
        width: trim-w,
        height: 12.5mm,
        inset: (x: 15.8mm, y: 2.8mm),
      )[
        #set text(font: f-serif, size: 8.8pt, fill: white)
        #align(horizon)[
          #grid(
            columns: (1fr, auto),
            [#text(font: f-sans, tracking: 0.9pt)[AI学教材编写组　编]],
            text(size: 8.0pt, fill: rgb("#F4EFE6"))[硅基通识教育出版中心 · 2026],
          )
        ]
      ]
    ]
  ]
]
