# AGENTS.md — 微积分自主刷题与命题系统入口指南

> **重要声明（给接手本仓库的 Agent）**：
> 本仓库的基础架构（`templates/`、`scripts/`、`references/`、`src/`、`papers/`）**已开发完成并处于稳定运行态**。
> 当用户要求“出新卷 / 出百题专项 / 交卷评卷 / 查进度”时，**请假设工程结构无需改动，严禁擅自重构目录、修改 `templates/` 或重写 `scripts/`**（除非用户明确要求改架构）。请直接遵循 `.agents/skills/calculus-exam/SKILL.md` 的分步流程执行。

## 六条不可违背的铁律

1. **只聚焦微积分**：范围仅含极限与连续、一元微积分、常微分方程、多元微积分、无穷级数，不出线代与概率（除非未来用户明确开启扩展）。
2. **双模式与防撞车命名**：
   - 每套新卷必须带上精确时间戳 `YYYYMMDD-HHMM`（如 `P03_20261206-1700_[L2]_一元积分基础巩固` 或百题专项 `D01_20261206-1710_[L2]_等价无穷小百题专项`）。
   - 支持 `exam`（综合限时卷，默认 100 分）与 `drill`（单题型高密度刷题卷，可出 20～100 题，用 Python 批量生成并校验）。
3. **先 Python 校验，再编译 PDF**：任何新题必须先通过 `src/<paper>/verify.py` 的 `SymPy` + `SciPy` 断言（退出码 `0`），再调用 `python scripts/build_paper.py --paper <ID>` 输出双 PDF 到 `papers/`。
4. **严格按难度标尺控题**：出题前必须先读取 `references/difficulty_rubric.md`（原子知识点与混合定级规则）与 `references/calibration_anchors.md`（标尺样题），禁止在 `L2` 卷混入 `L3` 多层嵌套题。
5. **源码与产物物理隔离**：`papers/` 只放最终编译好的带标题 PDF，禁止把 `.typ`、`.md`、`.py` 放进 `papers/`。
6. **绝对路径禁令与数据隔离**：一律使用仓库相对路径；个人记录、错题与复盘 PDF 全放 `profile/`（已被 `.gitignore` 忽略）。

## 详细作业手册

- 请完整阅读并按步骤执行：`.agents/skills/calculus-exam/SKILL.md`
- 若首次运行缺少 `profile/`，先引导或代为执行：`python scripts/init_profile.py`
