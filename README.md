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
