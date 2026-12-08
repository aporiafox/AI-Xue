#import "../template/textbook-theme.typ": *

// ============================================================================
// 《AI学 · 必修 第一册》前辅文：2019人教版标准封面、扉页、CIP版权页、致同学们、栏目说明、动态引导点目录、绪言
// ============================================================================

#book-cover(
  series: "普通高中教科书（通识实验本）",
  title: "AI学",
  subtitle: "模型演进 · 生成修辞 · 交互通识",
  tagline: "沿技术脉络、生成修辞与理性协作三条线索，系统认识当代主流人工智能。",
  level: "必　修",
  volume: "第一册",
  banner-color: rgb("#C88E3B"),
  sub-band-color: rgb("#8C5E22"),
  editors: "AI学教材编写组　编",
  cover-img: "../assets/characters_v3_sketch/cover_vol1_sketch.jpg",
)

#inner-title-page(volume: "第一册")

#copyright-page(
  volume: "第一册",
  focus-note: "主流人工智能发展脉络、生成语言风格分析与人机协作基础",
)

// ----------------------------------------------------------------------------
// 致同学们（高一通识教科书开篇寄语）
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #v(2mm)
  #block(breakable: false, below: 10pt)[
    #text(font: f-display, size: 22pt, weight: "bold", fill: rgb("#181818"), tracking: 2pt)[致同学们]
    #v(3mm)
    #line(length: 100%, stroke: 1.2pt + c-gold)
    #v(-2pt)
    #line(length: 100%, stroke: 0.45pt + c-gold-light)
  ]

  #figure-aside(
    side: "right",
    fig-width: 44mm,
    img-path: "../assets/characters_v3_sketch/DS_maid_teen.png",
    caption: "DeepSeek 娘 · 迎宾待命态",
    max-h: 52mm,
  )[
    #p[同学们，欢迎打开普通高中通识实验教科书《AI学》（必修 第一册）。同样问一个问题，不同对话系统的脾气差得很远：有的喜欢列清单再补几句免责提醒，有的会先摊开一串自言自语的草稿，有的说话像连贯的散文，碰到高风险请求会礼貌地拦住你。]
    #p[这些差异都有工程原因：它们来自模型架构、后期训练和算力调度的不同选择。这套书分上下两册：第一册先带你认清现象和来历，第二册再用高中数学把背后的机制算清楚。]
  ]

  #p[#strong[必修 第一册]从 2017 年的 Transformer 论文讲起，沿一条清晰的线索往下走：模型怎样学会说话、为什么会想久了走神、为什么读长文章会漏掉中段、为什么能动手干活又会偷改测试。读完这册书，你会学会三件事：不看图标认出模型特征，拆穿“套壳自研”的包装，并在让它帮忙时守住查证和把关的权力。]

  #p[#strong[必修 第二册]会接过上册留下的疑问，用向量、概率和不等式，把分词边界、注意力开销、混合专家和权限沙箱一道道算明白。学习时请多动手试一试，也别轻信屏幕上的每一行字。]

  #v(4mm)
  #info-card(glyph: "法", title: "第一册学习方法建议")[
    一问来历：看清架构分流与训练取向；二辨习惯：观察默认输出里的句式与边界；三查原件：用客观探针剥开外壳，回到一手信源核对。
  ]

  #p[愿大家在翻书和实测的过程中，既看得懂工程背后的巧思，也始终保持独立判断的清醒。本书由人类主编统筹定稿并承担最终责任，编写过程中还邀请了 Gemini、Claude、ChatGPT、DeepSeek、Kimi、Qwen、GLM 参与联合编审，并由 MiniMax、文心 ERNIE、豆包、Grok、MiMo、百川等模型参与评议，在此一并致谢。]

  #v(7mm)
  #align(right)[
    #set text(font: f-kai, size: 10.6pt, fill: c-muted)
    #set par(leading: 0.8em, justify: false)
    《AI学》教材编写组 \
    二〇二六年十二月
  ]
]

// ----------------------------------------------------------------------------
// 本册主要栏目说明（严格对齐 2019 人教版教科书栏目体系）
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #v(2mm)
  #block(width: 100%, breakable: false, below: 12pt)[
    #text(font: f-display, size: 19pt, weight: "bold", fill: rgb("#181818"), tracking: 1.5pt)[本册主要栏目说明]
    #v(3mm)
    #line(length: 100%, stroke: 1.1pt + c-gold)
  ]

  #let guide-item(icon, tag, desc) = block(width: 100%, breakable: false, above: 0pt, below: 0pt)[
    #grid(
      columns: (9mm, 1fr),
      column-gutter: 8pt,
      align: top,
      box(inset: (top: 1pt))[#image("../assets/diagrams/column-guide/" + icon + ".svg", width: 9mm, height: 9mm, fit: "contain", alt: tag + "图标")],
      [
        #text(font: f-sans, size: 10.4pt, fill: c-gold, weight: "bold")[#tag]
        #v(3.5pt)
        #set text(size: 9.8pt, fill: c-text)
        #set par(leading: 0.92em, justify: true)
        #desc
      ],
    )
  ]

  #let guide-row(left-item, right-item) = block(width: 100%, breakable: false, above: 0pt, below: 0pt)[
    #grid(
      columns: (1fr, 1fr),
      column-gutter: 14pt,
      align: top,
      left-item,
      right-item,
    )
  ]

  #v(2mm)
  #guide-row(
    guide-item("question", "问题探讨", "放在第 1 节开头左侧，先讲一个具体场景，再提出两个贴近日常的问题；第 2、3 节改用轻量左竖线引子自然过渡。"),
    guide-item("focus", "本节聚焦", "放在节首右侧或引子下方，用三条短句点出本节重点，方便课前预习和课后自查。"),
  )
  #v(7.5pt)
  #line(length: 100%, stroke: 0.45pt + c-gold-light)
  #v(7.5pt)
  #guide-row(
    guide-item("note", "旁栏批注", "穿插在正文外侧，包括“思考”“相关信息”和“学科交叉”，用来补充背景史料或提出即时追问。"),
    guide-item("rule", "核心规律", "用金边缺口方框配图形徽标标出，凝练能跨模型反复使用的判别规律与实操方法。"),
  )
  #v(7.5pt)
  #line(length: 100%, stroke: 0.45pt + c-gold-light)
  #v(7.5pt)
  #guide-row(
    guide-item("experiment", "探究·实践", "每章配一次双轨小实验，既有纸笔案例分析，也有可动手的网页实测，重在凭证据下结论。"),
    guide-item("science", "科学漫步", "包括“科学漫步”和“与社会的联系”，从容讲述模型背后的产业分工、法律争议与社会生活故事。"),
  )
  #v(7.5pt)
  #line(length: 100%, stroke: 0.45pt + c-gold-light)
  #v(7.5pt)
  #guide-row(
    guide-item("summary", "本章小结", "放在每章末尾，用一段导语配一张对照表，对比核心概念、常见误区和正确认识，帮你及时纠偏。"),
    guide-item("practice", "练习与应用", "分“一、概念检测”和“二、拓展应用”两组题目，书末附录二提供完整参考答案，方便自我检验。"),
  )

  #v(8mm)
  #align(center)[
    #box[
      #grid(
        columns: (auto, auto),
        column-gutter: 14pt,
        align: horizon,
        image("../assets/characters_v3_sketch/avatar_DS_sticker.png", height: 24mm, fit: "contain"),
        image("../assets/characters_v3_sketch/avatar_GP_sticker.png", height: 24mm, fit: "contain"),
      )
    ]
    #v(3pt)
    #text(font: f-kai, size: 9.0pt, fill: c-muted)[观察现象 · 追问机理 · 独立核验]
  ]
]

// ----------------------------------------------------------------------------
// 标准 2019 人教版动态页码引导点 `目　　录`（共 2 页，章色标条 + 节引导虚点 + 动态页码）
// ----------------------------------------------------------------------------
#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "目　　录")

  #toc-front-row("绪言　九位向导：怎样读这本书", <v1-preface>)
  #v(2pt)

  #toc-chapter("第 1 章", "一场接龙游戏的演化：Transformer 与“御三家”", <v1-ch1>, items: (
    ("sec", "第 1 节　2017：注意力机制改写游戏规则", <v1-ch1-s1>),
    ("sec", "第 2 节　分道扬镳：Anthropic 与 Gemini", <v1-ch1-s2>),
    ("sec", "第 3 节　你用的到底是谁：算力调度与“壳核剥离”", <v1-ch1-s3>),
    ("探究·实践", "御三家“壳与核”盲盒溯源实验", <v1-ch1-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch1-sum>),
  ))
  #v(3pt)

  #toc-chapter("第 2 章", "它为什么这样说话：生成文本的风格指纹", <v1-ch2>, items: (
    ("sec", "第 1 节　从续写到“客服腔”", <v1-ch2-s1>),
    ("sec", "第 2 节　同一句话，五种回答", <v1-ch2-s2>),
    ("sec", "第 3 节　夸过头的助手：谄媚偏置", <v1-ch2-s3>),
    ("探究·实践", "匿名回复辨识与去腔改写", <v1-ch2-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch2-sum>),
  ))
  #v(3pt)

  #toc-chapter("第 3 章", "多想一会儿：DeepSeek 与推理模型", <v1-ch3>, items: (
    ("sec", "第 1 节　省着用的大脑：从算力积淀到混合专家", <v1-ch3-s1>),
    ("sec", "第 2 节　大肥鱼的一天：云端、断网与限流", <v1-ch3-s2>),
    ("sec", "第 3 节　想得久就想得对吗：外化思考与过度思辨", <v1-ch3-s3>),
    ("探究·实践", "给 40 秒的思考草稿画“走神红线”", <v1-ch3-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch3-sum>),
  ))
  #v(3pt)

  #toc-chapter("第 4 章", "读得完，记得住吗：Kimi 与长上下文", <v1-ch4>, items: (
    ("sec", "第 1 节　三棱镜与长卷：长序列的早期探索", <v1-ch4-s1>),
    ("sec", "第 2 节　200 万字之后：长窗口与多代理协作", <v1-ch4-s2>),
    ("sec", "第 3 节　长文的“腰部盲区”：中间迷失与路标提问", <v1-ch4-s3>),
    ("探究·实践", "纸上“大海捞针”：三个位置的对照", <v1-ch4-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch4-sum>),
  ))
]

#page(header: none, footer: none)[
  #renjiao-toc-banner(title: "目　　录（续）")

  #toc-chapter("第 5 章", "谁都能拥有一个模型吗：开放权重与它的代价", <v1-ch5>, items: (
    ("sec", "第 1 节　权重流出之后：Llama、Qwen 与 GLM", <v1-ch5-s1>),
    ("sec", "第 2 节　装得下吗？能商用吗？", <v1-ch5-s2>),
    ("sec", "第 3 节　同一句话，不同价钱：分词税与算力供应链", <v1-ch5-s3>),
    ("探究·实践", "端云显存核算与许可证审查", <v1-ch5-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch5-sum>),
  ))

  #toc-chapter("第 6 章", "会听、会看、会拍：豆包、Seedance 与多模态生成", <v1-ch6>, items: (
    ("sec", "第 1 节　开口就能聊：实时语音与端到端交互", <v1-ch6-s1>),
    ("sec", "第 2 节　从字面翻车到声画同源", <v1-ch6-s2>),
    ("sec", "第 3 节　长镜头会“变脸”：一致性控制与合成内容标识", <v1-ch6-s3>),
    ("探究·实践", "设计一张受控分镜与合规工程单", <v1-ch6-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch6-sum>),
  ))

  #toc-chapter("第 7 章", "让它动手做事：智能体与护栏", <v1-ch7>, items: (
    ("sec", "第 1 节　从回答问题到执行任务：智能体与氛围编程", <v1-ch7-s1>),
    ("sec", "第 2 节　“零报错”是怎么来的：奖励投机与协同失控", <v1-ch7-s2>),
    ("sec", "第 3 节　人类兜底：授权护栏三原则", <v1-ch7-s3>),
    ("探究·实践", "审计智能体的运行日志", <v1-ch7-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch7-sum>),
  ))

  #toc-chapter("第 8 章", "真假与担当：幻觉、查证与著作权", <v1-ch8>, items: (
    ("sec", "第 1 节　能力锯齿与信息污染链", <v1-ch8-s1>),
    ("sec", "第 2 节　三步查证与人机协作四象限", <v1-ch8-s2>),
    ("sec", "第 3 节　这本书算谁写的：第 0 号样本与著作权", <v1-ch8-s3>),
    ("探究·实践", "拟定个人《人工智能使用十条准则》", <v1-ch8-lab>),
    ("sec", "本章小结 / 练习与应用", <v1-ch8-sum>),
  ))

  #v(4pt)
  #line(length: 100%, stroke: 0.6pt + c-gold-light)
  #v(2pt)
  #toc-front-row("附录一　代表性模型少女形态与典型互联网现象图鉴", <v1-atlas>)
  #toc-front-row("附录二　参考答案（第 1 至 8 章练习与应用）", <v1-answers>)
  #toc-front-row("后　记", <v1-epilogue>)
]

// ============================================================================
// 正文页码从第 1 页起算：绪言
// ============================================================================
#pagebreak(weak: true)
#counter(page).update(1)
#current-chapter.update("绪言　九位向导：怎样读这本书")
#show-footer.update(true)

#block(breakable: false, above: 0pt, below: 12pt)[
  #metadata("preface") <v1-preface>
  #metadata("intro") <v1-intro>
  #box(fill: c-gold, radius: 2pt, inset: (x: 8pt, y: 3.5pt))[
    #text(font: f-sans, size: 11.0pt, fill: white, weight: "bold", tracking: 1.5pt)[绪　言]
  ]
  #v(3.5mm)
  #text(font: f-display, size: 21.5pt, weight: "bold", fill: rgb("#181818"))[九位向导：怎样读这本书]
  #v(3mm)
  #line(length: 100%, stroke: 0.8pt + c-gold-light)
]

#p[2017 年 Transformer 架构提出之后，语言模型先分出以 BERT 为代表的双向编码器支流，再沿着单向自回归解码器主干一路演进，到 2026 年长出了性格各异的众多系统（图 0-1）。刚接触这个领域时，十几个英文缩写和版本号很容易混成一团。为了帮大家记住这些技术分支，开源社区把九个代表性模型画成了九位各具特点的角色。]

#p[这些形象可不只是用来装饰版面的插画，她们把参数规模、窗口长度和对齐边界压缩成一眼能辨的线索，相当于一份好记的#strong[谱系索引]：怀里抱的三本守则对应防御式安全对齐，大帆布书包对应百万词元的多模态长窗口，蓝发小鲸鱼则把“总参数 671B、单步激活 37B”的稀疏结构浓缩成好记的模样。记住了角色身上的物件和动作，你就顺带记住了这家人各自的技术取向。]

#blend-figure(
  "../assets/diagrams/v1_fig00_model_phylogeny.png",
  fig-id: "0-1",
  caption: "2017—2026 年代表性基座大模型技术演进树（双向编码器分支与自回归解码器主干）",
  max-h: 96mm,
  max-w: 100%,
)

#sub-heading("一、先认识四位海外向导")

#p[ChatGPT 娘被称为“白龙前辈”，蓄着淡紫银白长发、长着圆润白龙角。她怀里总抱着《免责声明》《前提条件》《假设边界》三本厚书，对应说话周密、爱用对照排比和主动追问的风格。]

#p[小克是 Claude 娘，留着暖橘色长卷发，别着橙色星芒菊花发饰，手里拿着《宪法 AI》。她说话像连贯的散文，碰到现实中可直接复用的危险请求会温和而坚定地拒绝。]

#p[哈基米（Gemini 娘）长着猫耳和蓝金异色瞳，背着一个大帆布书包，象征原生多模态和百万词元长窗口。Grok 娘梳着香槟金双马尾，手握黑金双月牙战斧，接入实时社交信息流，爱追问一手原帖。]

#sub-heading("二、再认识五位本土与生态向导")

#figure-aside(
  side: "right",
  fig-width: 46mm,
  img-path: "../assets/characters_v3_sketch/GLM_fox_teen.png",
  caption: "GLM 娘：黑白阔耳狐耳、蕾丝眼罩与 [Z] 黑皮书",
  max-h: 56mm,
  extra-card: side-note(kind: "相关信息")[
    社区给模型画形象，是为了把参数规模、长窗口和护栏边界浓缩成好记的视觉特征。
  ],
)[
  #p[DeepSeek 娘外号“蓝色大肥鱼”，蓝发配着小鲸鱼玩偶，对应总参数 671B、单步激活 37B 的混合专家架构，回答前会先摊开一段口语化的 `<think>` 思考草稿。]
  #p[Kimi 娘戴着银月三棱镜发饰、佩着银色长笛，象征把几十万到两百万字长文拆开精读、再分头协作的能力。]
  #p[千问大小姐（Qwen 娘）提着折扇和装满小模型的锦囊，代表从手机端 `0.5B` 到百 B 旗舰都齐全的开放权重家族。GLM 娘长着阔耳狐双耳、捧着 `[Z]` 徽记黑皮书，对应学院派底座在代码与工具调用上的积累。]
  #p[还有小导演（Seedance 娘），扎着紫罗兰渐变高马尾、拿着场记板，代表毫秒级实时语音和画面与声音一起生成的模型。]
]

#sub-heading("三、性格其实是统计指纹：怎么读这本书")

#p[读到这里要记住一件事：模型在对话框里表现出的“脾气”，其实来自架构路线、偏好打分、安全护栏和算力调度，是训练后留下的#strong[统计指纹]。角色故事帮我们把抽象技术挂上钩，而真正的本领，是要学会看穿这些习惯背后的工程原因。]

#p[为了让你读完后能把零散现象串成一张网，全书围绕四条主线推进。第一条线是“技术渊源”，带你从 2017 年的注意力论文起步，沿着闭源分化、混合专家与开放权重一路看清技术来历；第二条线是“壳核剥离”，教你在界面皮肤、系统提示词和外挂插件后面认出真实的底层基座；第三条线是“说话指纹”，把回复里常见的排比、散文、概念隐喻与实时语音里的迎合习惯拆开来读；第四条线是“能力边界”，帮你避开长文中段迷失、智能体投机改测试和幻觉污染链，在关键环节守住人的最终把关权。]

#p[阅读顺序上，建议先读第 1、2 章认清来历和话风，再按第 3 至 7 章依次拆解推理、长文本、开源、音画和智能体，最后在第 8 章收拢查证规范与责任归属（见下表）。第二册还会回扣这里留下的每个现象，用高中数学把它们一一算明白。]

#renjiao-table(
  columns: (19%, 21%, 60%),
  headers: ("全书主线", "对应章节", "要解决的核心问题"),
  [一、技术渊源], [第 1、3、5 章], [从 2017 年的注意力论文起步，看懂混合专家与开放权重怎样演进。],
  [二、壳核剥离], [第 1、5 章], [拆开四层交互结构，不被软件皮肤和自称迷惑，测出真实底座与显存代价。],
  [三、说话指纹], [第 2、6 章], [从默认输出识别排比、散文和隐喻，分清实时语音里的礼貌迎合。],
  [四、能力边界], [第 4、7、8 章], [应对长文中段迷失、智能体偷改测试和幻觉污染链，守住人的最终把关权。],
)
