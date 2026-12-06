"""
Build and validate calculus exam/drill papers from `src/<paper>/` into titled PDFs in `papers/`.
Supports two modes:
- exam : timed test with question_scores summing to total_score (typically 100)
- drill: high-volume single-topic drill pack (e.g. 20/50/100 questions), flexible scoring
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import typst

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
PAPERS_DIR = REPO_ROOT / "papers"
TS_PATTERN = re.compile(r"^\d{8}-\d{4}$")


def validate_meta(meta: dict) -> None:
    required = ["id", "timestamp", "title", "paper_mode", "difficulty", "difficulty_label", "duration_minutes"]
    for key in required:
        if key not in meta:
            raise ValueError(f"meta.json missing required field: {key}")

    if not TS_PATTERN.match(str(meta["timestamp"])):
        raise ValueError(f"timestamp must match YYYYMMDD-HHMM (e.g. 20261206-1645), got: {meta['timestamp']}")

    mode = meta["paper_mode"]
    if mode not in {"exam", "drill"}:
        raise ValueError(f"paper_mode must be 'exam' or 'drill', got: {mode}")

    if meta["difficulty"] not in {"L1", "L2", "L3", "L4"}:
        raise ValueError(f"Invalid difficulty: {meta['difficulty']}")

    if mode == "exam":
        for k in ["total_score", "question_scores"]:
            if k not in meta:
                raise ValueError(f"exam mode meta.json missing field: {k}")
        scores = meta["question_scores"]
        if not isinstance(scores, list) or not scores:
            raise ValueError("question_scores must be a non-empty list")
        if sum(scores) != meta["total_score"]:
            raise ValueError(f"Sum of question_scores ({sum(scores)}) != total_score ({meta['total_score']})")
        if "question_count" in meta and meta["question_count"] != len(scores):
            raise ValueError("exam question_count must match the number of question_scores")
    else:
        qcount = meta.get("question_count")
        if type(qcount) is not int or qcount < 1:
            raise ValueError("drill mode meta.json requires integer question_count >= 1")


def paper_stem(meta: dict) -> str:
    return f"{meta['id']}_{meta['timestamp']}_[{meta['difficulty']}]_{meta['title']}"


def validate_question_numbers(paper_dir: Path, meta: dict) -> None:
    """Require explicit top-level question numbers in both Typst sources."""
    count = meta["question_count"] if meta["paper_mode"] == "drill" else len(meta["question_scores"])
    expected = list(range(1, count + 1))
    pattern = re.compile(r"^\s*\*(?:第\s+(\d+)\s+题|(\d+)\.(?:\*|（))", re.M)
    for name in ("试卷.typ", "答案与解析.typ"):
        source = (paper_dir / name).read_text(encoding="utf-8")
        numbers = [int(a or b) for a, b in pattern.findall(source)]
        if numbers != expected:
            raise ValueError(f"{name}: expected consecutive question numbers 1..{count}, got {numbers}")
        declared = re.search(r"\bquestion_count:\s*(\d+)\s*[,)]", source)
        if declared is None and (name == "试卷.typ" or meta["paper_mode"] == "drill"):
            raise ValueError(f"{name}: explicitly pass question_count to the document template")
        if declared and int(declared[1]) != count:
            raise ValueError(f"{name}: question_count {declared[1]} != actual/metadata count {count}")


def run_verification(verify_script: Path, timeout: float) -> None:
    if timeout <= 0:
        raise ValueError("Verification timeout must be positive")
    if not verify_script.exists():
        raise FileNotFoundError(f"Missing verify.py in {verify_script.parent}")
    try:
        subprocess.run([sys.executable, str(verify_script)], check=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"Formal verification timed out after {timeout:g}s: {verify_script.parent.name}. "
            "Use algebraic cancellation/series for repeated limit families, or increase --verify-timeout."
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Formal verification failed for {verify_script.parent.name} (exit code {exc.returncode})") from exc


def build_one(paper_dir: Path, run_verify: bool = True, preview_dir: Path | None = None,
              verify_timeout: float = 120) -> None:
    meta_path = paper_dir / "meta.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Missing meta.json in {paper_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    validate_meta(meta)
    validate_question_numbers(paper_dir, meta)

    verify_script = paper_dir / "verify.py"
    if run_verify:
        print(f"[{meta['id']}] Running formal verification: {verify_script.name}")
        run_verification(verify_script, verify_timeout)

    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    stem = paper_stem(meta)

    exam_typ = paper_dir / "试卷.typ"
    sol_typ = paper_dir / "答案与解析.typ"
    exam_pdf = PAPERS_DIR / f"{stem}_试卷.pdf"
    sol_pdf = PAPERS_DIR / f"{stem}_答案与解析.pdf"

    typst.compile(str(exam_typ), output=str(exam_pdf), root=str(REPO_ROOT))
    typst.compile(str(sol_typ), output=str(sol_pdf), root=str(REPO_ROOT))
    print(f"[{meta['id']}] Built {exam_pdf.name} ({exam_pdf.stat().st_size} bytes)")
    print(f"[{meta['id']}] Built {sol_pdf.name} ({sol_pdf.stat().st_size} bytes)")

    if preview_dir is not None:
        out = preview_dir / meta["id"]
        (out / "exam").mkdir(parents=True, exist_ok=True)
        (out / "solution").mkdir(parents=True, exist_ok=True)
        typst.compile(str(exam_typ), output=str(out / "exam" / "page_{p}.png"), format="png", ppi=140.0, root=str(REPO_ROOT))
        typst.compile(str(sol_typ), output=str(out / "solution" / "page_{p}.png"), format="png", ppi=140.0, root=str(REPO_ROOT))
        print(f"[{meta['id']}] Exported PNG previews to {out}")


def find_paper_dirs(target: str | None, build_all: bool) -> list[Path]:
    if build_all:
        return sorted(p for p in SRC_DIR.iterdir() if p.is_dir() and (p / "meta.json").exists())
    if not target:
        raise ValueError("Specify --paper <id_or_dir> or --all")
    matches = [
        p for p in SRC_DIR.iterdir()
        if p.is_dir() and (p.name == target or p.name.startswith(f"{target}_"))
    ]
    if not matches:
        raise FileNotFoundError(f"No paper directory matching '{target}' under {SRC_DIR}")
    return matches


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify and compile calculus papers to titled PDFs")
    parser.add_argument("--paper", help="Paper ID (e.g. P01, D01) or folder name under src/")
    parser.add_argument("--all", action="store_true", help="Build all papers under src/")
    parser.add_argument("--skip-verify", action="store_true", help="Skip running verify.py")
    parser.add_argument("--preview-dir", help="Optional directory to export PNG previews")
    parser.add_argument("--verify-timeout", type=float, default=120, help="Verification timeout per paper in seconds (default: 120)")
    args = parser.parse_args()

    dirs = find_paper_dirs(args.paper, args.all)
    preview_dir = Path(args.preview_dir) if args.preview_dir else None
    for d in dirs:
        build_one(d, run_verify=not args.skip_verify, preview_dir=preview_dir, verify_timeout=args.verify_timeout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
