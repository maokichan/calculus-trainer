#import "../../templates/exam_base.typ": exam_doc

#show: exam_doc.with(
  paper_id: "P02",
  timestamp: "20261206-0944",
  title: "极限与一元微分学基础巩固",
  paper_mode: "exam",
  difficulty: "L2",
  difficulty_label: "考研基础巩固",
  duration_minutes: 90,
  total_score: 100,
  question_count: 14,
)

== 一、选择题（本题共 5 小题，每小题 5 分，共 25 分。每小题只有一个选项符合题目要求）

*1.* 当 $x -> 0$ 时，下列无穷小量中与 $x^2$ *等价*的是（　　）

#h(1.5em) (A) $1 - cos x$ #h(2.5em) (B) $ln(1 + x^2) + x^3$ #h(2.5em) (C) $tan x - sin x$ #h(2.5em) (D) $e^x - 1 - x$

#v(0.4em)

*2.* 函数 $f(x) = display((x^2 - 1)/(x(x - 1)))$ 在 $(-infinity, +infinity)$ 上的间断点情况为（　　）

#h(1.5em) (A) 仅有 1 个可去间断点 #v(0.25em)
#h(1.5em) (B) 仅有 1 个无穷间断点 #v(0.25em)
#h(1.5em) (C) 有 1 个可去间断点和 1 个无穷间断点 #v(0.25em)
#h(1.5em) (D) 有 1 个跳跃间断点和 1 个无穷间断点

#v(0.4em)

*3.* 设函数 $f(x)$ 在 $x = 1$ 处可导，且 $f'(1) = 2$，则 $display(lim_(h -> 0) (f(1 + 2h) - f(1 - h))/h) =$ （　　）

#h(1.5em) (A) $2$ #h(3.5em) (B) $3$ #h(3.5em) (C) $4$ #h(3.5em) (D) $6$

#v(0.4em)

*4.* 函数 $f(x) = x^3 - 3x^2 - 9x + 5$ 的极值情况为（　　）

#h(1.5em) (A) $x = -1$ 为极小值点，$x = 3$ 为极大值点 #v(0.25em)
#h(1.5em) (B) $x = -1$ 为极大值点，$x = 3$ 为极小值点 #v(0.25em)
#h(1.5em) (C) 仅有 1 个极大值点，无极小值点 #v(0.25em)
#h(1.5em) (D) 无极值点

#v(0.4em)

*5.* 曲线 $y = display((2x^2 + 1)/(x - 1))$ 的渐近线为（　　）

#h(1.5em) (A) 仅有一条铅直渐近线 $x = 1$ #v(0.25em)
#h(1.5em) (B) 仅有一条水平渐近线 $y = 2$ #v(0.25em)
#h(1.5em) (C) 有一条铅直渐近线 $x = 1$ 和一条斜渐近线 $y = 2x + 2$ #v(0.25em)
#h(1.5em) (D) 有一条铅直渐近线 $x = 1$ 和一条斜渐近线 $y = 2x - 2$

== 二、填空题（本题共 4 小题，每小题 5 分，共 20 分）

*6.* $display(lim_(x -> infinity) (1 + 2/x)^(3x)) =$ #box(width: 4.5cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*7.* $display(lim_(x -> 0) (e^x - 1 - x)/x^2) =$ #box(width: 4.5cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*8.* 设隐函数 $y = y(x)$ 由方程 $x^2 + x y + y^2 = 7$ 确定，则 $(1, 2)$ 处切线斜率 $lr((d y)/(d x)|)_((1,2)) =$ #box(width: 2.0cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*9.* 设 $f(x) = x e^(2x)$，则 $f''(0) =$ #box(width: 4.5cm, line(length: 100%, stroke: 0.6pt))。

#pagebreak()

== 三、解答题（本题共 5 小题，共 55 分。请写出核心推导与证明过程）

*10.（10 分）* 计算下列极限： \
（1）（5 分）$display(lim_(x -> 1) (sqrt(x) - 1)/(root(3, x) - 1))$； #h(3em) （2）（5 分）$display(lim_(x -> 0) (sin x - x cos x)/x^3)$。

#v(5.5cm)

*11.（11 分）* 设分段函数
$ f(x) = cases(x^2 + a x + b\, & x >= 0, sin(2x) + 1\, & x < 0) $
（1）（5 分）若 $f(x)$ 在 $x = 0$ 处连续，求 $b$ 的值； \
（2）（6 分）若 $f(x)$ 在 $x = 0$ 处可导，求 $a, b$ 的值及 $f'(0)$。

#v(5.8cm)

*12.（11 分）* 设参数方程 $cases(x = t^2 + 1, y = t^3 - 3t)$（$t > 0$）确定了函数 $y = y(x)$。 \
（1）（6 分）求 $display((d y)/(d x))$ 与 $display((d^2 y)/(d x^2))$（用参数 $t$ 表示）； \
（2）（5 分）求曲线在 $t = 2$ 对应点处的切线方程。

#pagebreak()

*13.（12 分）* 已知函数 $f(x) = x^4 - 4x^3$。 \
（1）（6 分）求 $f(x)$ 的单调区间与极值； \
（2）（6 分）求曲线 $y = f(x)$ 的凹凸区间与拐点。

#v(8.5cm)

*14.（11 分）* \
（1）（5 分）证明方程 $x^5 + x - 1 = 0$ 在区间 $(0, 1)$ 内*有且仅有*一个实根； \
（2）（6 分）设函数 $f(x)$ 在闭区间 $[0, 1]$ 上连续，在开区间 $(0, 1)$ 内可导，且 $f(0) = 0$，$f(1) = 1$。证明：存在 $xi in (0, 1)$，使得 $f'(xi) = 2xi$。
