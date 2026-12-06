"""
Initialize (or reset) a clean personal `profile/` directory for a new learner.
Reads available papers from `src/*/meta.json` so existing verified papers are
immediately listed in the learner's blank progress ledger.
"""

import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_papers(src_dir: Path) -> list[dict]:
    papers = []
    if not src_dir.exists():
        return papers
    for meta_path in sorted(src_dir.glob("*/meta.json")):
        papers.append(json.loads(meta_path.read_text(encoding="utf-8")))
    return papers


def build_paper_rows(papers: list[dict]) -> str:
    if not papers:
        return "| — | — | 暂无已生成试卷 | — | — | — | — |"
    rows = []
    for m in papers:
        pid = m["id"]
        ts = m.get("timestamp", "")
        diff = m["difficulty"]
        title = m["title"]
        mode = m.get("paper_mode", "exam")
        dur = m["duration_minutes"]
        stem = f"{pid}_{ts}_[{diff}]_{title}" if ts else f"{pid}_[{diff}]_{title}"
        exam_pdf = f"../papers/{stem}_试卷.pdf"
        sol_pdf = f"../papers/{stem}_答案与解析.pdf"
        time_col = f"共 {m.get('question_count', '?')} 题" if mode == "drill" else f"{dur} 分钟"
        rows.append(
            f"| **{pid}** | `{diff}` | {title} ({ts or '无戳'}) | {time_col} | 待作答 | — | "
            f"[试卷PDF]({exam_pdf}) · [解析PDF]({sol_pdf}) |"
        )
    return "\n".join(rows)


def refresh_paper_ledger(content: str, papers: list[dict]) -> str:
    """Append new papers without rewriting existing results or blueprint notes."""
    lines = content.splitlines(keepends=True)
    header = next((i for i, line in enumerate(lines) if line.startswith("| 卷号 |")), None)
    if header is None or header + 1 >= len(lines) or not lines[header + 1].startswith("| :"):
        raise ValueError("Cannot locate paper ledger table; existing file was left untouched")
    end = header + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    existing = "".join(lines[header + 2:end])
    additions = []
    for paper in papers:
        # Both the ID and batch timestamp identify a paper, including reused IDs.
        pid = re.escape(paper["id"])
        ts = paper.get("timestamp", "")
        rows = [line for line in existing.splitlines() if re.match(rf"\| \*\*{pid}\*\* \|", line)]
        if any(f"({ts or '无戳'})" in row for row in rows):
            continue
        additions.append(build_paper_rows([paper]) + "\n")
    if not additions:
        return content
    kept = [line for line in lines[header + 2:end] if "暂无已生成试卷" not in line]
    if kept and not kept[-1].endswith("\n"):
        kept[-1] += "\n"
    return "".join(lines[:header + 2] + kept + additions + lines[end:])


def write_profile_files(files: dict[Path, str], profile_dir: Path, force: bool = False) -> None:
    """Complete all backups before the first overwrite; abort if a backup fails."""
    existing = [path for path in files if path.exists()]
    if force and existing:
        backup_root = profile_dir / "backups"
        backup_root.mkdir(exist_ok=True)
        backup_dir = Path(tempfile.mkdtemp(prefix="reset-", dir=backup_root))
        for path in existing:
            shutil.copy2(path, backup_dir / path.name)
        print(f"[BACKUP] {backup_dir.relative_to(profile_dir)} ({len(existing)} files)")
    for path, content in files.items():
        if path.exists() and not force:
            print(f"[SKIP] {path.name} already exists")
            continue
        path.write_text(content, encoding="utf-8")
        print(f"[WRITE] {path.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize personal calculus profile")
    parser.add_argument("--name", default="Learner", help="Learner nickname")
    parser.add_argument("--exam", default="考研数学一/二/三（仅微积分）", help="Target exam")
    parser.add_argument("--difficulty", default="L2", choices=["L1", "L2", "L3", "L4"])
    parser.add_argument("--textbook", default="Stewart《微积分》双卷本", help="Reference textbook")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--force", action="store_true", help="Reset profile files after backing up all existing files")
    mode.add_argument("--refresh-papers", action="store_true", help="Append new papers, preserving results and learning records")
    args = parser.parse_args()

    profile_dir = REPO_ROOT / "profile"
    reviews_dir = profile_dir / "reviews"
    profile_dir.mkdir(parents=True, exist_ok=True)
    reviews_dir.mkdir(parents=True, exist_ok=True)

    papers = load_papers(REPO_ROOT / "src")
    if args.refresh_papers:
        ledger = profile_dir / "试卷台账与母题蓝图.md"
        if not ledger.exists():
            parser.error("Initialize the profile before using --refresh-papers")
        content = ledger.read_text(encoding="utf-8")
        updated = refresh_paper_ledger(content, papers)
        if updated != content:
            ledger.write_text(updated, encoding="utf-8")
        print("[OK] Paper ledger refreshed; existing results and learning records preserved.")
        return 0
    blueprint_tpl = (REPO_ROOT / "references" / "blueprint_template.md").read_text(encoding="utf-8")
    blueprint_content = blueprint_tpl.replace("{{PAPER_ROWS}}", build_paper_rows(papers))

    files = {
        profile_dir / "config.md": (
            f"# 个人学习配置\n\n"
            f"- **学习者**：{args.name}\n"
            f"- **目标考试**：{args.exam}\n"
            f"- **默认起步难度**：{args.difficulty}\n"
            f"- **参考教材**：{args.textbook}\n"
            f"- **交卷方式**：口述交卷为主（小题报答案，大题陈述思路与结果），可选局部拍照\n"
        ),
        profile_dir / "试卷台账与母题蓝图.md": blueprint_content,
        profile_dir / "学习记录.md": (
            "# 微积分学习状态与训练时间线\n\n"
            "> 每次交卷批改后由 Agent 自动更新，用于追踪做题时间、错题数量与错因分布。\n\n"
            "## 错因四分类累计统计\n\n"
            "| 错因类别 | 累计次数 | 主要涉及知识点 |\n"
            "| :--- | :---: | :--- |\n"
            "| **`概念记忆`** | 0 | — |\n"
            "| **`计算与符号`** | 0 | — |\n"
            "| **`构造与技巧`** | 0 | — |\n"
            "| **`节奏与审题`** | 0 | — |\n\n"
            "---\n\n"
            "## 做卷流水台账\n\n"
            "| 日期 | 卷号与难度 | 专题 | 错题统计（客观 / 主观） | 主要错因与暴露问题 | 下一步处方 |\n"
            "| :--- | :---: | :--- | :--- | :--- | :--- |\n"
        ),
        profile_dir / "错题与复盘.md": (
            "# 错题与复盘台账\n\n"
            "> 每道错题默认标记 `[待回炉]`；后续新卷中同类变式一次做对后更新为 `[已复刷]`。\n\n"
            "## 错题明细\n\n"
            "| 日期 | 试卷与题号 | 核心考点 | 错因标签 | 状态 | 关键复盘与避坑要点 |\n"
            "| :--- | :--- | :--- | :---: | :---: | :--- |\n"
        ),
    }

    write_profile_files(files, profile_dir, force=args.force)

    print("\nProfile initialized cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
