#import "../template/textbook-theme.typ": *

// ============================================================================
// 《AI学 · 必修 第二册》前辅文：2019人教版理科蓝封面、扉页、CIP版权页、致同学们、动态引导点目录、绪言
// ============================================================================

#book-cover(
  series: "普通高中教科书（通识实验本）",
  title: "AI学",
  subtitle: "底层机制 · 数理模型 · 伦理博弈",
  tagline: "从高维词向量几何、注意力二次方算力墙到智能体权限沙箱，运用高中初等数学算清人工智能的原理边界。",
  level: "必　修",
  volume: "第二册",
  banner-color: rgb("#3B789E"),
  sub-band-color: rgb("#23506D"),
  editors: "AI学教材编写组　编",
  cover-img: "../assets/characters_v3_sketch/cover_vol2_sketch.jpg",
)

#inner-title-page(
  series: "普通高中教科书（通识实验本）",
  title: "AI学",
  level: "必　修",
  volume: "第二册",
  editors: "AI学教材编写组　编",
)

#copyright-page(
  volume: "第二册",
  focus-note: "人工智能底层计算机制、初等数理微定理与人机社会博弈",
)

// ----------------------------------------------------------------------------
// 致同学们：《从现象直觉到定量核算》
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #v(2mm)
  #block(breakable: false, below: 10pt)[
    #text(font: f-display, size: 22pt, fill: c-sci-blue, weight: "bold", tracking: 2pt)[致同学们]
    #h(8pt)
    #text(font: f-kai, size: 11.5pt, fill: c-muted)[——从现象直觉到定量核算]
    #v(3mm)
    #line(length: 100%, stroke: 1.2pt + c-sci-blue)
    #v(-2pt)
    #line(length: 100%, stroke: 0.45pt + c-sci-light)
  ]

  #spread-block(
    side: "left",
    sidebar: [
      #v(1mm)
      #side-figure("../assets/characters_v3_sketch/avatar_DS_sticker.png", caption: "大肥鱼 · 探秘数理底座", max-h: 46mm)
      #v(3mm)
      #side-note(kind: "学科交叉")[
        本册仅调用高中数学必修与选择性必修基本工具：向量数量积、指对数幂运算、集合容斥、古典概型与二项分布。
      ]
    ],
    main: [
      #p[同学们好。如果说《AI学》（必修 第一册）带你认清了主流大模型的谱系渊源与交互现象，那么#strong[必修 第二册]将褪去表层叙事，直接深入神经网络与工程系统的底层机制，运用高中初等数学算清每一项核心能力与固有盲区的定量边界。]
      #p[全书八章分为上下两篇：#strong[上篇（第 1—4 章）]聚焦表征几何、注意力算力账本、概率采样与硬件屋顶，回答“离散符号如何化为几何运算、推理延迟受何物理定律制约”；#strong[下篇（第 5—8 章）]聚焦偏好对齐、群智表决、多模态扩散与沙箱分工，回答“模型为何偶发迎合失真、人机如何建立安全高效的主控秩序”。]
      #p[全书共设二十条微定理与工程判据，全部控制在二至四行初等推导之内，每章均配有一条由数学公式直接导出的高阶使用技巧，并附探究实验与分层习题。愿同学们在纸笔推演与对照实测中，把人工智能真正转化为机理透明、边界可控、经得起定量核验的科学工具。]
    ]
  )
  #v(5mm)
  #info-card(glyph: "法", title: "第二册学习方法")[
    第一册重在观察现象、辨析壳核；第二册转向推导公式、核算边界。凡遇惊艳演示或反常失误，先用高中向量、概率与不等式算清其约束条件。建议按“读清物理图像 → 手推二至四行核心式 → 用极端边界代入验算 → 迁移至提示词与沙箱工程习惯”四步精学：遇到概念炒作时先算尺度与阶数，遇到流畅结论时先查客观核验器与信息来源，遇到自动化工具时先定最小权限交集。
  ]
  #p[本版在人类主编统筹定稿与终审把关下，亦经过 Gemini、Claude、ChatGPT、DeepSeek、Kimi、Qwen、GLM 等硅基联合编审模型多轮推导核验与交叉审校（另有 MiniMax、文心 ERNIE、豆包、Grok、MiMo、百川等特邀评议模型，详见版权页与后记），以期公式严密、边界清晰。]
  #v(8mm)
  #align(right)[
    #set text(font: f-kai, size: 10.6pt, fill: c-muted)
    #set par(leading: 0.8em, justify: false)
    《AI学》教材编写组 \
    二〇二六年十二月
  ]
]

// ----------------------------------------------------------------------------
// 标准 2019 人教版动态页码引导点 `目　　录`（共 2 页，页码由 Typst 标签实时计算）
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "目　　录")

  #toc-front-row("绪言　当直觉不够用时", <preface-start>)
  #v(4pt)

  #toc-chapter("第 1 章", "文字怎样变成数：分词与词向量", <ch1-start>, items: (
    ("sec", "第 1 节　BPE 切分与字符盲区", <ch1-s1>),
    ("sec", "第 2 节　词向量空间与弦长恒等式", <ch1-s2>),
    ("探究·实践", "手推 BPE 合并与拆字计数实测", <ch1-lab>),
    ("sec", "本章小结 / 练习与应用", <ch1-review>),
  ))
  #v(8pt)

  #toc-chapter("第 2 章", "注意力的账本：因果掩码与二次方墙", <ch2-start>, items: (
    ("sec", "第 1 节　因果注意力与凸组合有界定理", <ch2-s1>),
    ("sec", "第 2 节　二次方墙、KV 显存与 MLA 压缩", <ch2-s2>),
    ("探究·实践", "并发槽位核算与长文“捞针”实测", <ch2-lab>),
    ("sec", "本章小结 / 练习与应用", <ch2-review>),
  ))
  #v(8pt)

  #toc-chapter("第 3 章", "掷一枚加权的骰子：Softmax 与温度", <ch3-start>, items: (
    ("sec", "第 1 节　Softmax 分布与温度缩放定理", <ch3-s1>),
    ("sec", "第 2 节　核采样截断与复读循环抑制", <ch3-s2>),
    ("探究·实践", "纸牌温度骰子与随机性实测", <ch3-lab>),
    ("sec", "本章小结 / 练习与应用", <ch3-review>),
  ))
  #v(8pt)

  #toc-chapter("第 4 章", "越大越好吗：规模法则、算力屋顶与 MoE", <ch4-start>, items: (
    ("sec", "第 1 节　规模幂律与流式延迟双瓶颈", <ch4-s1>),
    ("sec", "第 2 节　MoE 显存算力解耦与端云选型", <ch4-s2>),
    ("探究·实践", "机房显卡预算与开源底座选型", <ch4-lab>),
    ("sec", "本章小结 / 练习与应用", <ch4-review>),
  ))
]

#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "目　　录（续）")

  #toc-chapter("第 5 章", "讨好的数学：偏好对齐与对齐税", <ch5-start>, items: (
    ("sec", "第 1 节　从续写到助手：SFT、RLHF 与 DPO", <ch5-s1>),
    ("sec", "第 2 节　顺耳何时压过真话：迎合与对齐税", <ch5-s2>),
    ("探究·实践", "诱导提问会让模型改口吗", <ch5-lab>),
    ("sec", "本章小结 / 练习与应用", <ch5-review>),
  ))
  #v(4pt)

  #toc-chapter("第 6 章", "多问几次，多问几家：抽样、核验与表决", <ch6-start>, items: (
    ("sec", "第 1 节　多想与多试：测试时计算与 Pass@k", <ch6-s1>),
    ("sec", "第 2 节　多问几家：并联核验与多数表决", <ch6-s2>),
    ("探究·实践", "用纸牌模拟三票表决", <ch6-lab>),
    ("sec", "本章小结 / 练习与应用", <ch6-review>),
  ))
  #v(4pt)

  #toc-chapter("第 7 章", "看图与造片：池化盲区与扩散生成", <ch7-start>, items: (
    ("sec", "第 1 节　图像切块与池化次序丢失", <ch7-s1>),
    ("sec", "第 2 节　扩散加噪与音画同源生成", <ch7-s2>),
    ("探究·实践", "手算池化盲区与实测方位探针", <ch7-lab>),
    ("sec", "本章小结 / 练习与应用", <ch7-review>),
  ))
  #v(4pt)

  #toc-chapter("第 8 章", "给智能体划边界：权限、水印与人机分工", <ch8-start>, items: (
    ("sec", "第 1 节　最小权限交集与间接注入防线", <ch8-s1>),
    ("sec", "第 2 节　绿名单统计水印与溯源失效边界", <ch8-s2>),
    ("sec", "第 3 节　人机分工账本与著作权边界", <ch8-s3>),
    ("探究·实践", "最小权限沙箱表与个人时间账本", <ch8-lab>),
    ("sec", "本章小结 / 练习与应用", <ch8-review>),
  ))

  #v(4pt)
  #line(length: 100%, stroke: 0.6pt + c-sci-light)
  #v(2pt)
  #toc-front-row("附录一　全册八章核心数理微定理与工程判据速查总表", <app1-start>)
  #toc-front-row("附录二　第 1 至 8 章参考答案与方法回看", <app2-start>)
  #toc-front-row("后　记　算清概率之后，做自己的主控者", <epilogue-start>)
]

// ----------------------------------------------------------------------------
// 绪言：页码从第 1 页起算
// ----------------------------------------------------------------------------
#counter(page).update(1)
#current-chapter.update("绪言　当直觉不够用时")
#show-footer.update(true)

#page[
  #metadata("preface") <preface-start>
  #block(below: 4pt)[
    #grid(
      columns: (1fr, 45mm),
      column-gutter: 8pt,
      align: horizon,
      [
        #box(fill: c-sci-blue, radius: 2pt, inset: (x: 8pt, y: 3.5pt))[
          #text(font: f-sans, size: 11.0pt, fill: white, weight: "bold", tracking: 1.5pt)[绪　言]
        ]
        #v(2mm)
        #text(font: f-display, size: 21pt, weight: "bold")[当直觉不够用时]
      ],
      align(center + horizon)[
        #side-figure("../assets/characters_v3_sketch/avatar_QW_sticker.png", caption: "千问大小姐 · 执扇核算态", max-h: 26mm)
      ],
    )
    #v(1.5mm)
    #line(length: 100%, stroke: 0.8pt + c-sci-light)
  ]

  #spread-block(
    side: "right",
    main: [
      #sub-heading("一、为什么要用高中数学当显微镜")
      #p[第一册带大家观察过不少反直觉现象：能解奥数题的模型会数错 `strawberry` 里的字母 `r`，二十万字资料的正中间最容易遗漏线索，同一句问候五家说出五种腔调，追问一句“我觉得选 B 吧”它甚至会顺着改口。可光凭经验猜，还是分不清哪是偶发失误，哪是不可逾越的物理与数理边界。]
      #p[为什么文档拉长 10 倍，首字等待却会暴涨近百倍？为什么 671B 参数的稀疏模型在云端吐字飞快，却装不进一张 80 GB 单卡？拆开这些黑箱并不需要高深微积分，高中课堂学过的#strong[向量点积、指对数幂、集合交集与古典概型]，就是一台足够锐利的显微镜。]
    ],
    sidebar: [
      #info-card(glyph: "理", title: "读微定理的三步")[
        先看“它回答什么问题”，再掩住简证自己推一遍，最后代入极端边界查清前提何时失效。
      ]
    ]
  )

  #sub-heading("二、上册现象与下册章节对照")
  #p[下表把第一册见过的代表现象，对应到本册要算清的数学账本：]

  #renjiao-table(
    columns: (30%, 48%, 22%),
    inset-y: 4.2pt,
    headers: ("上册见到的现象", "下册要算的机制", "对应章节"),
    [数错 `strawberry` 与分词税], [BPE 压缩比、膨胀率与球面弦长恒等式], [第 1 章],
    [长文腰部出现“中间迷失”], [凸组合有界性、二次方算力墙与 KV 压缩], [第 2 章],
    [同一句话五种腔调、偶发复读], [Softmax 温度分差缩放与 Top-$p$ 核截断], [第 3 章],
    [大肥鱼 671B 却只动用 37B], [规模幂律、Roofline 带宽墙与 MoE 解耦], [第 4 章],
    [迎合提问者，或误拒正常运维], [迎合奖励反超不等式、过拒绝率与对齐税], [第 5 章],
    [长思考会跑偏，三家投票会越投越错], [有核验 $"Pass"@k$ 与无核验多数表决分岔], [第 6 章],
    [分不清左右方位，长片会变脸], [平均池化不可逆性与音画联合去噪词元], [第 7 章],
    [智能体越权删库、论文水印查重], [最小权限交集、二项分布水印与净省时界], [第 8 章],
  )

  #sub-heading("三、本册的单位约定")
  #p[为方便手算，全书参数以十亿（B，$10^9$）计，显存按十进制吉字节（GB，$10^9$ 字节）计，算力记为 GFLOPs（$10^9$ 次）或 TFLOPS（$10^(12)$ 次/秒）。算清这些数字后，你就能做 AI 的理性主控者。]
]
