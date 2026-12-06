// 统一批改与复盘报告模板

#let review_doc(
  paper_id: "P02",
  title: "",
  difficulty: "L2",
  date_str: "",
  summary: "",
  body,
) = {
  set document(title: paper_id + " [" + difficulty + "] 批改与诊断报告")
  set page(
    paper: "a4",
    margin: (top: 1.8cm, bottom: 1.8cm, left: 2.0cm, right: 2.0cm),
    footer: context [
      #set text(size: 8.5pt, fill: luma(110))
      #align(center)[#paper_id 诊断与速记补丁 ｜ 第 #counter(page).display() 页 / 共 #counter(page).final().first() 页]
    ],
  )

  set text(
    font: ("SimSun", "Songti SC", "Noto Serif CJK SC", "Microsoft YaHei", "PingFang SC", "New Computer Modern"),
    size: 10pt,
    lang: "zh",
  )
  set par(leading: 0.78em, spacing: 0.78em)
  set list(tight: false, spacing: 0.55em)
  show heading.where(level: 2): it => {
    v(0.55em)
    text(
      size: 11.5pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
      it.body,
    )
    v(0.2em)
  }

  align(center)[
    #text(
      size: 15pt,
      weight: "bold",
      font: ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei"),
    )[
      #paper_id：#title — 诊断与补丁 `[#difficulty]`
    ]
    #v(0.25em)
    #text(size: 9.2pt, fill: luma(80))[完成日期：#date_str ｜ #summary]
  ]

  body
}
