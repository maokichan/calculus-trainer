// 统一试卷排版模板（支持综合测试 exam 与百题专项 drill 双模式 + 时间戳防撞车）

#let exam_doc(
  paper_id: "P01",
  timestamp: "",
  title: "",
  paper_mode: "exam",
  difficulty: "L2",
  difficulty_label: "考研基础巩固",
  duration_minutes: 90,
  total_score: 100,
  question_count: 14,
  body,
) = {
  let ts_tag = if timestamp != "" { " ｜ 批次：" + timestamp } else { "" }
  let mode_label = if paper_mode == "drill" { "高密度专项刷题" } else { "综合限时自测" }
  let full_title = paper_id + (if timestamp != "" { "_" + timestamp } else { "" }) + " [" + difficulty + "] " + title
  set document(title: full_title)

  set page(
    paper: "a4",
    margin: (top: 2.0cm, bottom: 2.0cm, left: 2.0cm, right: 2.0cm),
    header: context {
      if counter(page).get().first() > 1 [
        #set text(size: 8.5pt, fill: luma(110))
        #grid(
          columns: (1.5fr, 1fr),
          align: (left, right),
          [#paper_id ｜ #title ｜ #difficulty · #difficulty_label],
          if paper_mode == "drill" [
            专项刷题（共 #question_count 题）#ts_tag
          ] else [
            限定时长：#duration_minutes 分钟 ｜ 满分：#total_score 分
          ],
        )
        #v(-0.4em)
        #line(length: 100%, stroke: 0.4pt + luma(200))
      ]
    },
    footer: context [
      #set text(size: 8.5pt, fill: luma(110))
      #align(center)[第 #counter(page).display() 页 / 共 #counter(page).final().first() 页]
    ],
  )

  set text(
    font: ("SimSun", "Songti SC", "Noto Serif CJK SC", "Microsoft YaHei", "PingFang SC", "New Computer Modern"),
    size: 10.5pt,
    lang: "zh",
  )
  set par(leading: 0.8em, spacing: 0.85em)
  show heading.where(level: 2): it => {
    v(0.7em)
    text(
      size: 12pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
      it.body,
    )
    v(0.3em)
  }

  align(center)[
    #text(
      size: 15.5pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
    )[
      #paper_id：#title
    ]
    #v(0.35em)
    #text(size: 9.4pt, fill: luma(70))[
      模式：#mode_label ｜ 难度：\[#difficulty · #difficulty_label\]#ts_tag ｜ 校验：SymPy/SciPy 通过
    ]
  ]

  v(0.4em)
  box(
    width: 100%,
    inset: 10pt,
    radius: 4pt,
    stroke: 0.7pt + luma(140),
    fill: luma(248),
  )[
    #set text(size: 9.8pt)
    #if paper_mode == "drill" [
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 12pt,
        row-gutter: 8pt,
        [*难度等级*：#difficulty（#difficulty_label）],
        [*题量规模*：共 #question_count 题],
        [*答对题数*：\_\_\_\_\_\_\_\_ / #question_count],
        [*建议总时长*：#duration_minutes 分钟],
        [*开始日期*：\_\_\_\_-\_\_\_\_-\_\_\_\_],
        [*实际耗时*：\_\_\_\_\_\_ 分钟],
      )
    ] else [
      #grid(
        columns: (1.1fr, 0.9fr, 1fr),
        row-gutter: 8pt,
        [*难度等级*：#difficulty（#difficulty_label）],
        [*限定时长*：#duration_minutes 分钟],
        [*自测得分*：\_\_\_\_\_\_\_\_ / #total_score],
        [*开始时间*：\_\_\_\_ : \_\_\_\_],
        [*交卷时间*：\_\_\_\_ : \_\_\_\_],
        [*实际耗时*：\_\_\_\_\_\_ 分钟（#question_count 题）],
      )
    ]
  ]
  v(0.4em)
  text(size: 9.2pt, fill: luma(90))[
    #if paper_mode == "drill" [
      *专项刷题说明*：本卷用于单一题型高频肌肉记忆巩固，建议分段速刷后核对答案 PDF，重点记录反复出错的变式模式。
    ] else [
      *作答与交卷说明*：请在限定时长内自记时独立完成。口述交卷时，选择题与填空题直接报答案；解答题陈述核心思路、关键中间表达式与最终结果即可。
    ]
  ]

  body
}
