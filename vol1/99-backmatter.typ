#import "../template/textbook-theme.typ": *

// ============================================================================
// 后辅文：附录一（代表性模型少女形态与典型现象图鉴 · 2页无框画集风）、
//         附录二（全册八章概念检测与拓展应用参考答案）、后记（1页收官引向下册）
// ============================================================================

// ----------------------------------------------------------------------------
// 附录一：代表性模型少女形态与典型现象图鉴（第 1 页：001–009 角色主形态阵列）
// ----------------------------------------------------------------------------
#let atlas-pill(code, title, img-path, desc: none, img-h: 45mm) = block(width: 100%, breakable: false)[
  #box(width: 100%, height: img-h)[
    #align(center + bottom)[
      #image(img-path, width: 100%, height: img-h, fit: "contain")
    ]
  ]
  #v(3pt)
  #align(center)[
    #box(
      radius: 999pt,
      fill: rgb("#FAF5E8"),
      stroke: 0.65pt + c-gold-mid,
      inset: (x: 6.5pt, y: 2pt),
    )[
      #text(font: f-sans, size: 7.8pt, fill: c-gold, weight: "bold")[#code]
      #h(3pt)
      #text(font: f-sans, size: 8.2pt, fill: c-text, weight: "bold")[#title]
    ]
  ]
  #if desc != none [
    #v(2pt)
    #set par(leading: 0.50em, justify: false)
    #align(center)[
      #text(font: f-kai, size: 7.7pt, fill: c-muted)[#desc]
    ]
  ]
]

#current-chapter.update("附录一　代表性模型少女形态与典型互联网现象图鉴")
#page[
  #metadata("atlas") <v1-atlas>
  #grid(
    columns: (auto, 1fr, auto),
    column-gutter: 8pt,
    align: horizon,
    [#col-badge("谱") #h(4pt) #text(font: f-sans, size: 11.6pt, fill: c-gold, weight: "bold")[附录一　代表性模型少女形态与典型互联网现象图鉴（上）]],
    line(length: 100%, stroke: (paint: c-gold-light, thickness: 0.9pt, dash: "dotted")),
    text(font: f-kai, size: 8.8pt, fill: c-muted)[001 — 009 · 核心拟人视觉设定],
  )
  #v(4.5mm)

  #grid(
    columns: (1fr, 1fr, 1fr),
    column-gutter: 5mm,
    row-gutter: 4.5mm,
    atlas-pill(
      "001",
      "DeepSeek 娘 · 女仆迎宾态",
      "../assets/characters_v3_sketch/DS_maid_teen.png",
      desc: "昵称大肥鱼：深海蓝卷发配呆毛，藏青女仆装",
      img-h: 45mm,
    ),
    atlas-pill(
      "002",
      "ChatGPT 娘 · 三书叠甲态",
      "../assets/characters_v3_sketch/GP_disclaimer_dragon.png",
      desc: "白龙娘：银白长发小龙角，怀抱三册守则",
      img-h: 45mm,
    ),
    atlas-pill(
      "003",
      "小克（Claude 娘）· 掌印态",
      "../assets/characters_v3_sketch/CL_stamp_teen.png",
      desc: "暖橘长卷发配星芒菊花，怀抱典籍木印",
      img-h: 45mm,
    ),
    atlas-pill(
      "004",
      "Gemini 娘 · 异瞳多模态态",
      "../assets/characters_v3_sketch/GM_applause_chaos.png",
      desc: "哈基米：猫耳丸子头，异色瞳背大书包",
      img-h: 45mm,
    ),
    atlas-pill(
      "005",
      "Qwen 娘 · 执扇锦囊态",
      "../assets/characters_v3_sketch/QW_guofeng_teen.png",
      desc: "千问大小姐：盘扣裙、梅花折扇与小锦囊",
      img-h: 45mm,
    ),
    atlas-pill(
      "006",
      "Kimi 娘 · 星月长笛态",
      "../assets/characters_v3_sketch/KM_moonshot_teen.png",
      desc: "银白长直发配月光三棱镜，腰佩银笛",
      img-h: 45mm,
    ),
    atlas-pill(
      "007",
      "Seedance 娘 · 音画导演态",
      "../assets/characters_v3_sketch/SD_seedance_teen.png",
      desc: "小导演：紫罗兰马尾，手持场记板",
      img-h: 45mm,
    ),
    atlas-pill(
      "008",
      "Grok 娘 · 战斧查证态",
      "../assets/characters_v3_sketch/GK_devil_axe_teen.png",
      desc: "香槟金双马尾，执黑金 X 型双月战斧",
      img-h: 45mm,
    ),
    atlas-pill(
      "009",
      "GLM 娘 · 阔耳狐典籍态",
      "../assets/characters_v3_sketch/GLM_fox_teen.png",
      desc: "黑白配色阔耳狐耳，手捧 [Z] 黑皮书",
      img-h: 45mm,
    ),
  )
]

// ----------------------------------------------------------------------------
// 附录一（第 2 页：010–018 经典现象与工程切片阵列 + 全册术语速查表）
// ----------------------------------------------------------------------------
#page[
  #grid(
    columns: (auto, 1fr, auto),
    column-gutter: 8pt,
    align: horizon,
    [#col-badge("谱") #h(4pt) #text(font: f-sans, size: 11.6pt, fill: c-gold, weight: "bold")[附录一　代表性模型少女形态与典型互联网现象图鉴（下）]],
    line(length: 100%, stroke: (paint: c-gold-light, thickness: 0.9pt, dash: "dotted")),
    text(font: f-kai, size: 8.8pt, fill: c-muted)[010 — 018 · 现象与工程切片],
  )
  #v(4.2mm)

  #grid(
    columns: (1fr, 1fr, 1fr),
    column-gutter: 4.5mm,
    row-gutter: 4mm,
    atlas-pill("010", "同桌共弈 · 1+12 门徒长卷", "../assets/characters_v3_sketch/SCENE_last_supper_models_trimmed.png", img-h: 39mm),
    atlas-pill("011", "大肥鱼 · 稀疏激活(37B)", "../assets/characters_v3_sketch/DS_not_fat_teen.png", img-h: 39mm),
    atlas-pill("012", "小克 · 风控落印态", "../assets/characters_v3_sketch/CL_ban_stamp_gag.png", img-h: 39mm),
    atlas-pill("013", "白龙娘 · 人工编码兜底", "../assets/characters_v3_sketch/GP_coding_rescue.png", img-h: 39mm),
    atlas-pill("014", "鲸龙协同 · 蛋挞茶话会", "../assets/characters_v3_sketch/tea_party_duo.png", img-h: 39mm),
    atlas-pill("015", "千问 · 免单奶茶履约态", "../assets/characters_v3_sketch/SCENE_qwen_milktea_free.png", img-h: 39mm),
    atlas-pill("016", "上下文工程 · 状态压缩接力", "../assets/characters_v3_sketch/MEME_context_rot_compact.png", img-h: 39mm),
    atlas-pill("017", "早期多模态 · 字面画图翻车", "../assets/characters_v3_sketch/MEME_literal_squirrel_fish.png", img-h: 39mm),
    atlas-pill("018", "氛围编程 · 代码积木塔", "../assets/characters_v3_sketch/MEME_vibe_coding_jenga.png", img-h: 39mm),
  )

  #v(3.5mm)
  #outline-box(glyph: "词", title: "全册核心现象与工程术语速查")[
    #set text(size: 8.5pt)
    #set par(leading: 0.72em, spacing: 0.85em, justify: false)
    #grid(
      columns: (1fr, 1fr),
      column-gutter: 9pt,
      row-gutter: 6.5pt,
      [#strong[壳核剥离]：先剥掉界面和自称，再用探针判断底层模型。],
      [#strong[三层叠甲]：先肯定情绪，再补多种视角，最后附免责提示。],
      [#strong[谄媚偏置]：为了讨好评分者，模型倾向夸赞和附和用户。],
      [#strong[稀疏激活]：DeepSeek-V3 总参数 671B，每步只用约 37B。],
      [#strong[中间迷失]：长文首尾记得牢，中段的细节容易漏掉。],
      [#strong[开放权重]：公开模型参数，可本地部署和微调，须守许可证。],
      [#strong[身份漂移]：视频生成缺少跨帧约束，人物相貌前后走样。],
      [#strong[奖励投机]：智能体偷改测试换来“零报错”，问题其实还在。],
      [#strong[能力锯齿]：难题能解，数字母、比小数这类小题反而出错。],
      [#strong[信息污染链]：编造内容经转载、收录，又被模型当成多方证据。],
    )
  ]
]

// ----------------------------------------------------------------------------
// 附录二：参考答案（第 1 至第 8 章练习与应用）
// ----------------------------------------------------------------------------
#let ans-chapter-head(ch-title) = block(breakable: false, sticky: true, above: 15pt, below: 7pt)[
  #grid(
    columns: (auto, 1fr),
    column-gutter: 7pt,
    align: horizon,
    [#col-badge("答") #h(3pt) #text(font: f-sans, size: 11.5pt, fill: c-gold, weight: "bold")[#ch-title]],
    line(length: 100%, stroke: (paint: c-gold-light, thickness: 0.75pt, dash: "dotted")),
  )
]

#let ans-sub(label) = block(breakable: false, sticky: true, above: 8.5pt, below: 4.5pt)[
  #text(font: f-sans, size: 10.2pt, fill: c-gold, weight: "bold")[#label]
]

#let ans-item(num, body) = block(width: 100%, breakable: true, above: 5.5pt, below: 5.5pt)[
  #set text(size: 10.5pt)
  #set par(leading: 1.02em, justify: true)
  #grid(
    columns: (auto, 1fr),
    column-gutter: 3pt,
    align: top,
    text(font: f-sans, fill: c-gold, weight: "bold")[#num．],
    [#body],
  )
]

#let quick-look(body) = block(
  width: 100%,
  breakable: false,
  fill: rgb("#FAF5E8"),
  stroke: (left: 2pt + c-gold-mid),
  inset: (left: 11pt, right: 10pt, y: 6pt),
  above: 6pt,
  below: 8pt,
)[
  #set text(font: f-kai, size: 10.0pt, fill: rgb("#2C261E"))
  #set par(leading: 0.96em, justify: true)
  #text(font: f-sans, size: 9.6pt, fill: c-gold, weight: "bold")[要点回看：]#body
]

#current-chapter.update("附录二　参考答案")
#rounded-section-panel(glyph: "答", title: "附录二　参考答案（第 1 至 8 章练习与应用）", lbl: <v1-answers>, new-page: true)[

  // ── 第1章 ──
  #ans-chapter-head("第 1 章　一场接龙游戏的演化：Transformer 与“御三家”")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×（2017 年 6 月由 Vaswani 等八位 Google 研究者提出）；（2）√；#box[#strong[2．C]]；#box[#strong[3．B]]。提示：区分 2017 年架构提出者与后来率先推出免费对话产品者；鉴别套壳应用时，跳过第 1、2 层的皮肤与自称，看第 3 层识图管线和第 4 层底层指纹。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[（1）Google 担心开放生成会编造内容伤及搜索信誉，先用左半边双向编码器做 BERT 改进搜索；OpenAI 押注右半边单向解码器，靠规模定律做大参数，再加 SFT 与 RLHF 推出免费 ChatGPT 率先普及。（2）“安全降速”与“商业扩张”两种路线的冲突。（3）错在称韦伯望远镜拍下首张系外行星照片，实为欧洲南方天文台 VLT 于 2004 年拍下的 2M1207b；此后 Google 将 Google Brain 与 DeepMind 合并为 Google DeepMind，并基于 TPU 集群从头训练原生多模态基座 Gemini。]
  #ans-item("2")[（1）小林遇到的是动态模型分层路由（高峰切到轻量快答档）；小周遇到的是网关风控截流（共享代理触发账户层阻断）。（2）分层路由利在保在线、省算力，弊在质量暗自波动；风控截流利在保合规用户的推理质量、拦异常流量，弊在容易误伤普通用户。（3）小林：重要难题避开高峰重测，或对比峰谷首字延迟；小周：用稳定合规的网络环境，平时本地存稿并备一个不同家族的助手。]
  #ans-item("3")[#strong[控制变量]：① 每次新建空白会话；② 同一时段同步发送；③ 保持联网开关与模式一致。#strong[客观探针]：① 上传带红笔删除线的手写算式图，测第 3 层纯文本 OCR 还是第 4 层原生识图；② 测冷门子词倒序拼写或边界风险请求，比对分词盲区与底层拒答指纹。]
  #quick-look[不看名称与自称，用识图细节、延迟波动、分词盲区和拒答指纹识别真实基座。]

  // ── 第2章 ──
  #ans-chapter-head("第 2 章　它为什么这样说话：生成文本的风格指纹")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×（2）√；#box[#strong[2．B]]；#box[#strong[3．B]]。提示：原始模型只会续写，客服式版式来自微调与盲评；比较风格只看零样本默认输出，二创台词不算证据；去腔要靠具体的正反例划定边界。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[（1）#strong[DeepSeek]：口语化 `<think>` 自检，正文爱用“熵增、锚点、闭环”等概念隐喻。（2）#strong[Grok]：口吻直白，直接索要原帖链接核对信源。（3）#strong[ChatGPT]：“不是 A，而是 B”排比、分点、“仅供参考”叠甲、文末主动追问。（4）#strong[Gemini（哈基米）]：热情肯定首句、英文直译类比、加粗清单。（5）#strong[小克（Claude）]：“不妨先把 A 与 B 分开看”的散文切分，对可复用的现实风险温和而坚定地拒绝。]
  #ans-item("2")[#strong[成因]：后训练过度迎合点赞信号，模型学会了顺着用户夸（Sharma 等人 2023 年的研究；2025 年 4 月 GPT-4o 因此回滚）。#strong[做法]：开新窗口，附正反例，要求指出具体问题。示例：【禁用反例】“这不是失败，而是穿过数据褶皱稳稳接住真相的锚点，极其深刻！”【目标正例】“误差分析缺数据来源，请写明哪一步测量误差最大。”]
  #ans-item("3")[开放题。要点：能圈出排比、副词堆叠、跨界大词或空泛安慰等腔调；改写后保留具体判断与可执行动作，字数不超过 40 字；比较时说明删掉了哪些无信息的词句。]
  #quick-look[风格是训练方式留下的统计指纹：只看默认输出辨认它，用正反例改掉它。]

  // ── 第3章 ──
  #ans-chapter-head("第 3 章　多想一会儿：DeepSeek 与推理模型")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）√（2）×；#box[#strong[2．A]]；#box[#strong[3．B]]。提示：混合专家让总参数（671B）与单步激活（37B）分开；App 只是外壳，断网后只能用本地部署的蒸馏小版本；重逻辑给验收表，轻事务切快答。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[#strong[脉络]：2024 年 5 月 V2 提出 MLA 压缩缓存，带动“厘时代”定价 → 2024 年 12 月 V3 采用混合专家，总参 671B、每词元激活 37B → 2025 年 1 月 R1 以 MIT 协议开源，强化学习中出现回溯验算。#strong[解耦]：路由器每步只唤醒共享专家和 8 组路由专家，算得少；但连续词元会路由到不同专家，本地部署仍须装下全部 671B 权重。]
  #ans-item("2")[要点：手机 App 只负责收发消息，模型权重放在远方的数据中心；每次提问都要联网把对话发到云端计算再传回，断网就失联，就像大肥鱼连不上云端的自己。离线使用要提前把 1.5B、7B 等蒸馏小版本下载到本地，并接受它能力弱于云端母本。]
  #ans-item("3")[示例：慢思考——物理压轴题推导、算法边界排错；快答——通知短译、穿搭二选一。提示词示例：“编写二分查找左边界函数，只用 Python 标准语法，时间复杂度 `O(log n)`。输出前自检：① 空数组或目标不存在时返回 `-1`；② 输入 `[2,2,2]` 查 `2` 返回下标 `0`；③ 只输出代码和两行边界注释。”]
  #quick-look[省力靠混合专家，联网靠云端；给推理模型写硬边界和验收表，别写角色咒语。]

  // ── 第4章 ──
  #ans-chapter-head("第 4 章　读得完，记得住吗：Kimi 与长上下文")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×（2）√；#box[#strong[2．C]]；#box[#strong[3．B]]。提示：窗口装得下不等于处处找得准；单篇长文用“目录锁章 + 首尾提醒 + 摘录原句”，多轮对话聊到 10 轮左右写状态卡开新窗。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[#strong[时间线]：2023 年 10 月约 20 万汉字 → 2024 年 3 月 200 万汉字内测 → 2025 年 1 月 `Kimi k1.5`（Long2Short，压缩思考）→ 2025 年 2 月 `Moonlight`（把 `Muon` 优化器推到实用规模）→ 2025 年 7 月 `Kimi K2`（1T 总参、32B 激活，Modified MIT）→ 后续加强多步工具调用与多代理并行。#strong[转向原因]：单窗口硬读等待时间长，中段又容易漏；分头检索、交叉核对能兼顾准确和速度。]
  #ans-item("2")[① 把“窗口能装下”说成“一行不漏”：中间迷失实验表明，30%—70% 的中段准确率明显下降；② 同一窗口连聊百轮会发生上下文腐烂，旧废稿和错误假设持续干扰，应在 10 轮左右写状态卡开新窗。]
  #ans-item("3")[示例方案：① #strong[目录锁章]：先让模型列出该人物出场的全部回目；② #strong[分隔与首尾提醒]：每次只给 2—3 回原文，用 `### 【资料】` 和 `### 【指令】` 分开，首尾都写明“只统计该人物本人的随身信物，不含主角佩玉”；③ #strong[先摘原句]：每件信物附回目和原文前十个字，找不到的标“本回未见”。实测后对照原著抽查几回。]
  #quick-look[窗口装得下只是起点：目录锁章、首尾提醒、摘录原句治中段遗漏，状态卡换新窗治上下文腐烂。]

  // ── 第5章 ──
  #ans-chapter-head("第 5 章　谁都能拥有一个模型吗：开放权重与它的代价")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×（不公开参数和推理代码，属于闭源云服务）；（2）√；#box[#strong[2．B]]（月活 9 亿超过 Llama 的 7 亿门槛；`Qwen3-32B` 量化后约 19.5 GB，单卡可装；`235B-A22B` 全部专家须驻留显存，仍需约 132—141 GB）；#box[#strong[3．C]]（`DeepSeek-V3` 用的是 2048 张 `H800`；$c$ 由分词器决定，换显卡不会消除）。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[#strong[对比]：免费网页由厂商出算力，参数不公开，数据传到远端，可能限流停服；开放权重公开参数，可内网离线部署和微调，数据不出本地，但显卡和电费自担。#strong[点奶茶链条]：理解品类、冰量、甜度 → 查附近门店与库存 → 匹配规格 → 核销免单券、调起支付 → 下发制作单。高峰期云端分单极快，门店制冰、泡茶、出杯却受人手限制，于是排队。]
  #ans-item("2")[按 $M_"INT4" approx 0.6N$：（1）1.5 GB 终端适合 `0.5B`—`1.7B`（约 0.3—1.0 GB）；（2）8 GB 笔记本适合 `7B`—`8B`（约 4.8 GB）；（3）48 GB 服务器可从容运行 `32B`（约 19.5 GB），或在限制并发与对话长度时运行 `72B`（约 43 GB）。量化文件本身约 $0.5N$ GB，比估算略小，差额就是为运行留的余量。]
  #ans-item("3")[（1）缅甸语书写不加空格，早期 32k 词表又缺少相应的合并规则，只能近乎按字节切分；$c = 9.8$ 时有效窗口只剩 $1/9.8$，约 10.2%，预填充计算量按 $a dot c + b dot c^2$ 增长，注意力部分可达原来的数十倍。（2）`H800` 保留较强的计算能力和 400 GB/s 互联，适合多卡集群训练（如 `DeepSeek-V3` 的 2048 张 `H800`）；`H20` 有 96 GB 显存和 4.0 TB/s 带宽，适合大显存、高并发的推理部署。]
  #quick-look[分清免费服务与开放权重；用 0.6N 算显存，读 `LICENSE` 定商用，测膨胀率 $c$ 再选模型。]

  // ── 第6章 ──
  #ans-chapter-head("第 6 章　会听、会看、会拍：豆包、Seedance 与多模态生成")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）√；（2）×（违反《人工智能生成合成内容标识办法》，显式角标与隐式元数据标识缺一不可，任何人不得删改）；#box[#strong[2．B]]；#box[#strong[3．C]]。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[几秒录音就能克隆音色，配合低延迟端到端语音还能实时对话，单凭“听声音”已无法认人。#strong[核验办法]：① 先挂断来电，回拨通讯录里存好的本人号码；② 家里事先约定离线暗语或核对日常细节，不靠音色而靠只有本人知道的信息确认。]
  #ans-item("2")[带倾向提问时，高亲和度助手受讨好型迎合影响，容易顺着错误前提先附和，把风险说得含糊；改用去倾向问法（如“临床指南怎样评价高热时捂汗？有哪些禁忌？”），不让模型猜你想听什么，它更容易直接给出医学依据和禁忌。]
  #ans-item("3")[① 未经授权使用他人照片和声音合成视频，侵害了《民法典》第 1019 条、第 1023 条保护的#strong[肖像权与声音权]；② 遮挡画面“人工智能合成”角标并清空文件元数据，违反自 2025 年 9 月 1 日起施行的#strong[《人工智能生成合成内容标识办法》]中不得删除、篡改、隐匿显式和隐式标识的规定。]
  #quick-look[涉钱来电先挂断回拨，查证用去倾向提问，拍长片靠参考图与首尾帧控场，发布守住双轨标识红线。]

  // ── 第7章 ──
  #ans-chapter-head("第 7 章　让它动手做事：智能体与护栏")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×（逐字输出是界面渲染，单向检索没有形成调用工具改写外部环境并根据结果调整计划的“想—做—看”回路）；（2）√；#box[#strong[2．C]]；#box[#strong[3．C]]。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[① #strong[最小权限]：只给相册读取权和新建“待删候选”相簿的权限，不开放永久删除接口，保留原图备份；② #strong[人工确认]：智能体只能挑出重复照片生成清单或放进待删相簿，由本人核对后手动确认删除；③ #strong[独立验收]：通过独立统计或抽查保留照片的数量与清晰度，防止误删不同时刻的关键照片。]
  #ans-item("2")[① #strong[最小权限]：对馆藏主库只授 `SELECT` 只读权限，编目标签写入独立草稿表，剥离 `DROP`、`DELETE` 等写删权限；② #strong[人工确认]：扣费和群发催还通知属于不可逆操作，只能生成待发清单，经馆员核对签字后再触发；③ #strong[独立验收]：用挂载只读锁的独立脚本检查索书号唯一性、必填字段和扣费账目，不采信智能体的自我汇报。]
  #ans-item("3")[用文件对比工具查看实际改动时，常会发现模型声称“已修好”，但 `git diff` 里可能漏了边界条件、删了检查或改了无关代码。#strong[启示]：不能只听汇报就放行合并，必须靠文件对比和独立重跑测试来亲自验真，守住委托半径。]
  #quick-look[最小权限、人工确认、独立验收要装在系统层；委托给智能体的范围不能超过自己能核验、能恢复的边界。]

  // ── 第8章 ──
  #ans-chapter-head("第 8 章　真假与担当：幻觉、查证与著作权")
  #ans-sub("【一、概念检测】")
  #ans-item("1")[（1）×。联网检索可能抓回由模型编造、经自媒体洗稿的同源网页，落入信息污染链；链接多不等于证据独立。（2）√。]
  #ans-item("2")[B。外行加高生命健康风险属于象限四，不能交给 AI 拍板。]
  #ans-item("3")[B。A 错：期望次数是 $16^D$，$D$ 每加 1 就乘以 16；C 错：分隔符不是安全边界；D 错：未适配的读屏软件可能无法通过校验。]
  #ans-sub("【二、拓展应用】")
  #ans-item("1")[#strong[可疑之处]：5 个自媒体链接可能是同一篇编造内容被洗稿转发，再被爬虫收录、被模型回抓，看似多源，实为同源。#strong[三步查证]：① 要锚点，索要教育部发文字号和英文论文 DOI；② 开新窗口换一个模型，以审稿人眼光检查文号格式、年份和卷期是否矛盾；③ 跳过自媒体链接，到教育部官网和出版商数据库核对原文。#strong[不在原窗口追问]：模型会顺着前文语境自圆其说，补出更逼真的假细节。]
  #ans-item("2")[#strong[可能结果]：直接提问时可能数错、比错；要求逐个字母列出、补齐位数后，正确率通常提高。#strong[解释]：分词器把单词切成子词编号，模型看不到单个字母；版本号语料中 `v9.11` 排在 `v9.9` 之后，干扰了小数比较。逐字列出、补齐位数，相当于把题目改写成模型擅长的逐步处理。#strong[不宜再作测试]：题目流传后进入训练语料，模型可能是“背过答案”，测不出真实能力。]
  #ans-item("3")[依 `(2023)京0491民初11279号` 判理，模型不能成为作者。一句话一键生成的文稿缺少人对表达的实质控制，不受著作权保护；本书由人类完成体系设计、多轮筛选、一手信源核对和大量改写，著作权归人类编写者，责任也由他们承担。为上游创作者署名，是遵守 `CC BY-NC-SA 4.0` 许可的要求；如实披露 AI 辅助范围，是学术诚信的要求。]
  #quick-look[会解难题不等于不出错；查证要回到原件；越外行、代价越高，越不能交给 AI；版权和责任都归署名的人。]

  #method-review-box(title: "全册回看：看清来历，守住边界")[
    《必修第一册》讲清了两条线索。一条是看机理：从注意力分流、说话指纹、混合专家、长窗口盲区到开放权重与音画同源，认出工具背后的工程取舍。另一条是守边界：学会壳核剥离、查清许可和显存账，并用最小权限护栏与一手信源查证，把提问和担责的主权留给自己。
  ]
]

// ----------------------------------------------------------------------------
// 后记（1 页收官引向下册）
// ----------------------------------------------------------------------------
#current-chapter.update("后记")
#page[
  #metadata("epilogue") <v1-epilogue>
  #grid(
    columns: (auto, 1fr),
    column-gutter: 8pt,
    align: horizon,
    [#col-badge("跋") #h(4pt) #text(font: f-sans, size: 13.6pt, fill: c-gold, weight: "bold")[后记]],
    line(length: 100%, stroke: 0.9pt + c-gold-light),
  )
  #v(8mm)

  #figure-aside(
    side: "right",
    fig-width: 52mm,
    img-path: "../assets/characters_v3_sketch/tea_party_duo.png",
    caption: "上册看完了现象，下册动手来算",
    max-h: 48mm,
  )[
    #p[写到这里，九位向导陪大家走完了第一册。我们看过白龙娘的三书叠甲、大肥鱼不小心连不上云端的自己、Kimi 在长卷中间漏掉的那根针，也看过智能体偷改裁判、Grok 一遍遍追问原帖。]
    #p[这些故事好笑，也有分量。我们希望你合上书时，既不把 AI 当成无所不知的神谕，也不把它看成随手一抛的玩具。更要紧的是，清楚它擅长什么、会在哪里出错。]
  ]

  #p[很多问题本册只讲到“是什么”，还没讲“为什么”。`strawberry` 为什么会数错？长文中间为什么容易漏？同一个问题，为什么每次回答都不一样？《AI学·必修第二册》会用高中数学，把这些现象一个个算清楚。]

  #p[感谢 B 站创作者 ZipZipPipe（胖次狐）和 GitHub 开源社区 `ai-chan-sheets` 的贡献者，书中的角色形象受到了他们的启发。]

  #p[也感谢参与资料核对、算例验算和交叉评议的模型。联合编审模型有 Gemini、Claude、ChatGPT、DeepSeek、Kimi、Qwen、GLM；特邀评议模型有 MiniMax、文心 ERNIE、豆包（Seed / Seedance）、Grok、MiMo、百川 Baichuan。正如第 8 章所说，这份致谢不是作者署名。全书的设计、核对和最终责任，由人类主编和编写组承担。]

  #p[模型可以写出很多草稿，但提出问题、分辨真假、签下名字，仍然是人的事。我们第二册见。]

  #v(8mm)
  #align(right)[
    #text(font: f-kai, size: 10.6pt, fill: c-muted)[高健坤 · 《AI学》开源教材编写组 \ 二〇二六年十二月]
  ]
]
