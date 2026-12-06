#import "../../templates/exam_base.typ": exam_doc

#show: exam_doc.with(
  paper_id: "P01",
  timestamp: "20261206-0642",
  title: "极限与一元微分学综合",
  paper_mode: "exam",
  difficulty: "L3",
  difficulty_label: "考研标准强化",
  duration_minutes: 120,
  total_score: 100,
  question_count: 14,
)

== 一、选择题（本题共 5 小题，每小题 5 分，共 25 分。每小题只有一个选项符合题目要求）

*1.* 当 $x -> 0$ 时，设无穷小量 $alpha(x) = e^(sin x) - 1 - x - 1/2 x^2$ 与 $c x^k$ 是等价无穷小（其中 $c != 0$ 为常数，$k$ 为正整数），则 $(c, k) =$ （　　）

#h(1.5em) (A) $(-1/6, 3)$ #h(2.5em) (B) $(-1/6, 4)$ #h(2.5em) (C) $(-1/8, 4)$ #h(2.5em) (D) $(1/24, 4)$

#v(0.4em)

*2.* 函数
$ f(x) = (e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1) dot (x^2 - 1)/((|x| - 1)(x - 2)) $
在 $(-infinity, +infinity)$ 上的间断点类型及个数为（　　）

#h(1.5em) (A) 1 个可去间断点，1 个跳跃间断点，1 个无穷间断点 \
#h(1.5em) (B) 2 个可去间断点，1 个无穷间断点 \
#h(1.5em) (C) 1 个可去间断点，2 个无穷间断点 \
#h(1.5em) (D) 2 个跳跃间断点，1 个无穷间断点

#v(0.4em)

*3.* 设函数 $f(x)$ 在 $(-infinity, +infinity)$ 上连续，且 $f(0) = 0$。则下列条件中*能够推出* $x = 0$ 为 $f(x)$ 极小值点的是（　　）

#h(1.5em) (A) $display(lim_(x -> 0) f(x)/(1 - cos x)) = 1$ #v(0.35em)
#h(1.5em) (B) $display(lim_(x -> 0) f(x)/x) = 0$ #v(0.35em)
#h(1.5em) (C) $f'(0) = 0$，且存在 $delta > 0$，使得当 $0 < |x| < delta$ 时 $f'(x)$ 存在且 $f'(x) > 0$ #v(0.35em)
#h(1.5em) (D) $display(lim_(n -> infinity) n^2 f(1/n)) = 1$

#v(0.4em)

*4.* 曲线 $y = display(x^2/(x - 1) e^(1/x))$ 的渐近线总共有（　　）

#h(1.5em) (A) 1 条 #h(3em) (B) 2 条 #h(3em) (C) 3 条 #h(3em) (D) 4 条

#v(0.4em)

*5.* 函数 $f(x) = (x^2 - x - 2) |x^3 - x|$ 在 $(-infinity, +infinity)$ 上不可导的点的个数为（　　）

#h(1.5em) (A) 0 #h(3.5em) (B) 1 #h(3.5em) (C) 2 #h(3.5em) (D) 3

== 二、填空题（本题共 4 小题，每小题 5 分，共 20 分）

*6.* $display(lim_(x -> 0) ((2(tan x - sin x))/x^3)^(1/x^2)) =$ #box(width: 4.5cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*7.* 设参数方程 $cases(x = ln(1 + t^2), y = t - arctan t)$（$t > 0$）确定了函数 $y = y(x)$，则 $lr((d^2 y)/(d x^2)|)_(t = 1) =$ #box(width: 3.8cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*8.* 设 $f(x) = x^2 ln(1 + 2x)$，则 $f^((6))(0) =$ #box(width: 4.5cm, line(length: 100%, stroke: 0.6pt))。

#v(0.6em)

*9.* 曲线 $y = e^x$ 上曲率最大的点的坐标为 #box(width: 5.5cm, line(length: 100%, stroke: 0.6pt))。

#pagebreak()

== 三、解答题（本题共 5 小题，共 55 分。请写出完整的推导与证明过程）

*10.（10 分）* \
（1）（5 分）求极限 $display(lim_(x -> +infinity) x^2 [e - (1 + 1/x)^(x + 1/2)])$； \
（2）（5 分）确定常数 $a, b$ 的值，使得 $display(lim_(x -> 0) (e^x - (a x^2 + b x + 1) cos x)/x^3)$ 存在（为有限值），并求出该极限值。

#v(5.2cm)

*11.（11 分）* 设分段函数
$ f(x) = cases(display((e^(a x) - 1 - b x)/x^2)\, & x > 0, display(4/3 x + c)\, & x <= 0) $
（1）（5 分）若 $f(x)$ 在 $x = 0$ 处连续，求参数 $a, b, c$ 之间应满足的关系式； \
（2）（6 分）若 $f(x)$ 在 $x = 0$ 处可导，求 $a, b, c$ 的值及 $f'(0)$。

#v(5.5cm)

*12.（11 分）* 设数列 $\{x_n\}$ 满足 $x_1 = 1$，$x_(n+1) = ln(1 + x_n)$（$n = 1, 2, dots$）。 \
（1）（6 分）证明数列 $\{x_n\}$ 收敛，并求 $display(lim_(n -> infinity) x_n)$； \
（2）（5 分）求极限 $display(lim_(n -> infinity) n x_n)$。

#pagebreak()

*13.（12 分）* 设函数 $f(x)$ 在闭区间 $[0, 1]$ 上连续，在开区间 $(0, 1)$ 内可导，且 $f(0) = 0$，$f(1) = 1$。证明： \
（1）（6 分）存在 $xi in (0, 1)$ 使得 $f(xi) = 1 - xi$，且存在两个不同的点 $eta_1, eta_2 in (0, 1)$，使得 $f'(eta_1) f'(eta_2) = 1$； \
（2）（6 分）存在两个不同的点 $eta_3, eta_4 in (0, 1)$，使得 $display(1/(f'(eta_3)) + 1/(f'(eta_4))) = 2$。

#v(8.2cm)

*14.（11 分）* 已知函数 $f(x) = x^2 e^(-x)$。 \
（1）（5 分）讨论关于 $x$ 的方程 $x^2 e^(-x) = a$（$a in RR$）的实根个数； \
（2）（6 分）当 $t > 0$ 时，过曲线 $y = f(x)$ 上的动点 $P(t, t^2 e^(-t))$ 作曲线的切线。求当 $t$ 取何值时，该切线在 $y$ 轴上的截距取得最大值，并求出此最大值。
