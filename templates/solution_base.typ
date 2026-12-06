// 统一答案与解析排版模板（支持 exam 与 drill 双模式 + 时间戳标识）

#let solution_doc(
  paper_id: "P01",
  timestamp: "",
  title: "",
  paper_mode: "exam",
  difficulty: "L2",
  difficulty_label: "考研基础巩固",
  duration_minutes: 90,
  total_score: 100,
  question_count: 14,
  subtitle: "形式化校验全题通过 ｜ 含解题切入点与书面踩坑提醒",
  body,
) = {
  let ts_tag = if timestamp != "" { " ｜ 批次：" + timestamp } else { "" }
  let full_title = paper_id + (if timestamp != "" { "_" + timestamp } else { "" }) + " [" + difficulty + "] " + title + " - 答案与解析"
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
          [#paper_id 答案与解析 ｜ #title（#difficulty）],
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
    size: 10.2pt,
    lang: "zh",
  )
  set par(leading: 0.85em, spacing: 0.85em)
  set list(tight: false, spacing: 0.7em)
  show heading.where(level: 2): it => {
    v(0.6em)
    text(
      size: 12pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
      it.body,
    )
    v(0.25em)
  }

  align(center)[
    #text(
      size: 15pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
    )[
      #paper_id 答案与解析：#title \[#difficulty · #difficulty_label\]
    ]
    #v(0.3em)
    #text(size: 9.5pt, fill: luma(80))[#subtitle#ts_tag]
  ]

  body
}
