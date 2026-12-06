# Calculus Trainer — 考研微积分自适应刷题与形式化命题系统

这是一个**自包含、可跨平台通过 Git 分发**的考研微积分专项训练仓库（仅聚焦微积分，不含线代与概率统计），兼顾 Stewart《微积分》的概念直觉与国内考研数学的规范解题训练。

## 核心特点

1. **先形式化检验、再出卷**：每套试卷先由 `SymPy` + `SciPy` 进行符号推导与数值反例检验，校验通过后由统一 `Typst` 模板编译为带日期时间戳与完整标题的 A4 试卷与解析 PDF。
2. **双刷题模式（综合考卷 `exam` + 百题专项 `drill`）**：既支持 100 分制限时模拟，也支持由 Agent 用 Python 批量生成的单题型 50–100 题高密度肌肉记忆训练包。
3. **明确可量化的难度体系（L1–L4）**：基于[原子知识点划分与混合定级规则](./references/difficulty_rubric.md)和[真题标尺样题](./references/calibration_anchors.md)，防止不同 AI 模型之间出现难度飘移。
4. **产物与源码分离**：做题时只需打开 [`papers/`](./papers/) 里的 PDF（文件名直接带卷号、时间戳、难度与专题标题），无需接触 `.typ` 源码与校验脚本。
5. **公共题库与个人进度解耦**：个人做题时间线、错因统计与 `[待回炉]` 错题台账独立存放在 `profile/`（已被 `.gitignore` 忽略），可直接推送到 GitHub 分享给朋友而不泄露个人记录。

---

## 新朋友冷启动（3 步上手）

1. **安装 Python 依赖**（无须安装 TeX Live，Typst 编译器已打包在轮子里）：
   ```bash
   pip install -r requirements.txt
   ```
2. **运行环境自检**（检查 Python 包与本机中文字体/Typst 编译）：
   ```bash
   python scripts/doctor.py
   ```
3. **初始化个人档案**（生成你自己的空白学习记录与错题台账）：
   ```bash
   python scripts/init_profile.py --name "你的昵称" --difficulty L2
   ```

初始化完成后，用任意支持 `AGENTS.md` 或 `.agents/skills/` 的 AI 编程助手打开本仓库目录即可开始：
- **开始刷现成试卷**：直接打开 `papers/` 中对应的 `*_试卷.pdf` 自记时作答，做完跟 Agent 说：*“我要交 P02，1-5 是 BCDBC，6-9 是 e^6, 1/2, -4/5, 4，大题思路如下……”*
- **出下一套新卷**：对 Agent 说：*“按 L2 难度给我出一套一元积分学基础巩固卷（P03），带入我之前的待回炉错题变式。”*

---

## 仓库结构

```text
.
├── AGENTS.md                         # 通用 AI Agent 入口指令
├── requirements.txt                  # Python 依赖清单
├── .agents/skills/calculus-exam/     # Skill 流程定义与手写图预处理脚本
├── templates/                        # 公共 Typst 排版模板（跨平台字体栈）
├── references/                       # L1-L4 难度判定表、标尺样题、Stewart-考研术语桥接
├── scripts/
│   ├── doctor.py                     # 环境与字体自检
│   ├── init_profile.py               # 个人档案初始化 / 重置
│   └── build_paper.py                # 校验并编译 src/ -> papers/ 带标题 PDF
├── src/                              # 试卷源码与 Python 校验脚本（做题者无需关心）
├── papers/                           # 【做题区】带标题的试卷 PDF 与解析 PDF
└── profile/                          # 【个人区，gitignored】配置、学习记录、错题与复盘 PDF
```

## 更新个人台账

新增试卷后，运行下面的命令追加新卷，已有作答状态、得分、母题勾选和备注会保留，学习记录与错题本不会被改写：

```bash
python scripts/init_profile.py --refresh-papers
```

普通初始化会跳过已有文件。只有需要重置整个个人档案时才使用 `--force`；覆盖前会将所有已有档案文件备份到 `profile/backups/reset-*/`。需要恢复时，将对应备份中的文件复制回 `profile/`。备份与个人档案一样不会提交到 Git。

## 生成与校验约定

- 题目源文件采用显式、连续的顶层编号：`*1.*`，带分值时可写 `*10.（10 分）*`；解析采用相同编号或 `*第 1 题*`。题号必须严格为 `1..N`，不能跳号、重复或漏题。
- `build_paper.py` 在编译前核对试卷、解析和元数据的题量。`exam` 的题数取 `question_scores` 长度，`drill` 取 `question_count`。试卷模板必须显式传入 `question_count`，drill 解析模板也必须传入。动态生成的题目应先导出为带显式编号的 `.typ`。
- `papers/` 的 PDF 文件名由 `meta.json` 的字段和 `paper_stem()` 统一决定。源码 Markdown 的校验链接使用 `./verify.py`，PDF 链接使用 `../../papers/<stem>_试卷.pdf`；保留 Markdown 副本时需同步题目、解析与链接。
- 批量生成脚本存放在 `src/<卷目录>/generate.py`。同一元数据与参数必须生成相同题目和源文件；正式构建前重跑 `verify.py`。
- 对同一参数族反复求极限时，优先采用适用条件明确的符号消元或级数主部，避免百次调用通用 `sp.limit()`。参考生成器用精确有理运算消去可去奇点，并在非线性样例上检查导数定义；不使用无界并发。
- 每套卷的校验默认限时 120 秒，超时或崩溃会中止构建。确有复杂题需要时可使用 `--verify-timeout 300` 调整；`--skip-verify` 只供排版调试，不能跳过题量门禁，也不能作为正式交付依据。

导数定义专项的可运行样例是 [drill_generator_template.py](.agents/skills/calculus-exam/examples/drill_generator_template.py)。先在 `src/<卷目录>/meta.json` 填好 drill 元数据，再运行：

```bash
python .agents/skills/calculus-exam/examples/drill_generator_template.py --output-dir "src/<卷目录>" --count 100
python scripts/build_paper.py --paper "<卷目录>"
```

脚本会保留一份 `generate.py`，并导出 `verify.py`、元数据、试卷与解析源码。后续在该卷目录的元数据基础上重跑 `python src/<卷目录>/generate.py` 即可复现。

## 开发检查

```bash
python -m unittest discover -s tests -v
python scripts/doctor.py
python scripts/build_paper.py --all
```

环境自检在内存中编译 PDF，不依赖系统临时目录可写；退出码 `1` 表示缺依赖，`2` 表示编译或模板访问失败。GitHub Actions 会安装中文字体，并运行回归测试、自检与所有试卷的校验编译。
