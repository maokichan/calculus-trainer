---
name: calculus-exam
description: >-
  Step-by-step postgraduate calculus exam and high-volume drill workflow inside
  this stable standalone repository: choose mode (exam or 50-100 question drill),
  calibrate L1-L4 difficulty via atomic knowledge units and anchors, generate
  and formally verify problems with SymPy/SciPy, compile timestamped titled PDFs
  via build_paper.py, grade verbal/optional handwritten answers, and log state
  under profile/. Use whenever the user asks to generate a calculus test/drill,
  grade answers, or review progress.
---

# Calculus Exam & Drill Playbook（循循善诱执行手册）

> **给后续接手 Agent 的前置提示**：
> 本仓库已经完成工程化搭建。**不要修改 `templates/`、`scripts/` 或仓库结构**，只需严格按照下面 5 个步骤在 `src/`、`papers/` 和 `profile/` 中读写文件、运行已有脚本即可。

---

## Step 0：启动检查（每次新对话先做这 2 件事）

1. 检查 `profile/` 是否存在：
   - 若不存在，运行：`python scripts/init_profile.py`
   - 若用户是第一次使用且不确定环境是否齐全，运行：`python scripts/doctor.py`
2. 读取以下 4 个核心上下文文件（**不要跳过**）：
   - `profile/config.md`（确认用户当前默认难度，如 `L2`）
   - `profile/试卷台账与母题蓝图.md`（确认下一个可用卷号 `P0X` 或专项号 `D0X`，避免撞号）
   - `profile/错题与复盘.md`（找出所有标记为 `[待回炉]` 的错题，本次出题优先编入变式）
   - `references/difficulty_rubric.md` 与 `references/calibration_anchors.md`（锚定原子知识点数与混合嵌套上限）

---

## Step 1：确定本次卷型（`exam` vs `drill`）与时间戳

与用户需求对齐后，确定：
- **模式 A：`exam`（综合限时测试卷）**：编号 `P03`, `P04`...，默认 14 题、总分 `100`、`L2` 限时 `90` 分钟 / `L3` 限时 `120` 分钟。
- **模式 B：`drill`（高密度单题型专项刷题卷）**：编号 `D01`, `D02`...，针对 1–2 个薄弱母题集中出 **20 / 50 / 100 道**变式题（例如“等价无穷小百题”“导数定义 50 题”“参数二阶导 30 题”）。
  - **重要技巧**：若题量 $\ge 20$，**不要纯靠手写硬凑 100 道题**（极易算错、重复或漏题）！请参考 `.agents/skills/calculus-exam/examples/drill_generator_template.py`，用 Python 脚本**参数化生成变式 $\to$ 去重 $\to$ 逐题跑 `SymPy` 验算 $\to$ 自动输出 `试卷.typ` 与 `答案与解析.typ`**！
- **生成当前时间戳**：获取当前系统时间拼成 `YYYYMMDD-HHMM`（例如 `20261206-1650`），作为目录与文件名的防撞车标识：
  - 源码目录：`src/<ID>_<TIMESTAMP>_[<DIFF>]_<TITLE>/`
  - 示例：`src/P03_20261206-1650_[L2]_一元积分学基础巩固/` 或 `src/D01_20261206-1700_[L2]_等价无穷小百题专项/`

---

## Step 2：命题、编写 `verify.py` 并运行校验（强制门禁）

1. 先按 `references/difficulty_rubric.md` 核对每题的原子知识点（AKU）数量与混合规则：
   - **出 `L2` 卷时特别注意**：单题最多 2 个同模块 AKU 顺序串联；**严禁出现 3–4 阶复合泰勒抵消、Stolz 定理或跨章强综合**。
   - 若涉及凹凸性、拐点、渐近线，务必先看 `references/stewart_kaoyan_bridge.md`。
2. 编写 `src/<folder>/verify.py`（参考 `.agents/skills/calculus-exam/examples/verify_template.py`）：
   - 每道计算/极限/积分/微分方程题都要有 `assert` 断言；
   - 每道选择题必须断言 `len(set(选项值)) == 4`（杜绝等价选项）并验证干扰项错因；
   - 证明题必须在 2–4 个具体测试函数上做数值校验。
3. **运行检验**：执行 `python src/<folder>/verify.py`，**必须全部 PASS（退出码 0）**才可进入下一步。

---

## Step 3：写入 `meta.json` 与 `.typ`，调用统一脚本编译双 PDF

1. 先读 `.agents/skills/calculus-exam/examples/typst_cheatsheet.md`，避开常见 Typst 坑（特别是 `\{x_n\}` 大括号转义、`cases(...)` 逗号转义、Tall fraction 行距 `#v(0.35em)`）。
2. 在 `src/<folder>/` 下创建：
   - `meta.json`（`exam` 模式示例与字段约束见 `scripts/build_paper.py` 中的 `validate_meta`）：
     ```json
     {
       "id": "P03",
       "timestamp": "20261206-1650",
       "title": "一元积分学基础巩固",
       "paper_mode": "exam",
       "difficulty": "L2",
       "difficulty_label": "考研基础巩固",
       "duration_minutes": 90,
       "total_score": 100,
       "question_scores": [5, 5, 5, 5, 5, 5, 5, 5, 5, 10, 11, 11, 12, 11]
     }
     ```
     若为 `drill` 模式，`paper_mode` 设为 `"drill"`，用 `"question_count": 100` 替代 `total_score`/`question_scores`。
   - `试卷.typ`（开头 `#import "../../templates/exam_base.typ": exam_doc`）
   - `答案与解析.typ`（开头 `#import "../../templates/solution_base.typ": solution_doc`）
   - （可选同步保留 `试卷.md` 与 `答案与解析.md` 方便检索）
3. **运行统一编译命令**（自动复跑 `verify.py`、校验总分、编译双 PDF 到 `papers/` 并生成预览 PNG）：
   ```bash
   python scripts/build_paper.py --paper <ID> --preview-dir <scratch_dir>
   ```
4. **交付前最后检查（Gate Check）**：
   - 使用 `read_file` 至少查看 `exam/page_1.png` 与 `solution/page_1.png`，确认无方框乱码、无公式重叠、大括号显示正常、标题与时间戳正确；
   - **禁止向用户剧透答案**，交付时只给出 `papers/<ID>_<TIMESTAMP>_[<DIFF>]_<TITLE>_试卷.pdf` 路径与交卷提示。

---

## Step 4：口述评卷（或可选拍照评卷）

收到用户交卷后（常见为“小题报答案，大题口述思路与最终结果”）：
1. 对照 `src/<folder>/答案与解析.typ` 核对每题正误。
2. 对主观题采用**双维度反馈**：
   - **思路与结论是否正确**（能不能拿到主干思路分）；
   - **考研书面严谨性踩坑提醒**（明确指出考场落笔必写的声明，例如闭区间连续/开区间可导、唯一极值转全局最值、参数二阶导除以 $x'(t)$ 等）。
3. 若遇到用户上传手写图片，先运行 `.agents/skills/calculus-exam/scripts/preprocess_submission.py` 生成高清局部切片再读取，存疑步先转述确认再判分。

---

## Step 5：生成复盘 PDF 并更新个人状态台账（`profile/`）

1. 在 `profile/reviews/` 生成 `<ID>_<TIMESTAMP>_[<DIFF>]_批改与复盘.md` 与对应的 `.typ`（引入 `../../templates/review_base.typ` 编译为 `.pdf`，方便用户免开编辑器阅读）。
2. 更新 `profile/学习记录.md`：追加一行流水记录，并累加错因四分类计数（`概念记忆` / `计算与符号` / `构造与技巧` / `节奏与审题`）。
3. 更新 `profile/错题与复盘.md`：新错题标 `[待回炉]`；本次做对的旧错题变式改为 `[已复刷]`。
4. 更新 `profile/试卷台账与母题蓝图.md` 中的试卷状态与母题勾选 `[x]`。
