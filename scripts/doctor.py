"""
Environment health check for the standalone Calculus Trainer repository.
Verifies Python version, required packages, and Typst CJK + math rendering.
"""

import importlib
from pathlib import Path
import sys
import tempfile

REQUIRED_PACKAGES = [
    ("sympy", "SymPy symbolic verification"),
    ("numpy", "NumPy numerical arrays"),
    ("scipy", "SciPy root/optimization checks"),
    ("typst", "Typst offline PDF compiler"),
    ("PIL", "Pillow image preprocessing (optional for handwritten photos)"),
]


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    print(f"Repo root : {repo_root}")
    print(f"Python    : {sys.version.split()[0]}")

    missing = []
    for pkg, desc in REQUIRED_PACKAGES:
        try:
            mod = importlib.import_module(pkg)
            ver = getattr(mod, "__version__", "installed")
            print(f"  [OK] {pkg:<8} ({ver}) - {desc}")
        except ImportError:
            print(f"  [MISSING] {pkg:<8} - {desc}")
            missing.append(pkg)

    if missing:
        print("\nInstall missing dependencies with:")
        print("  pip install -r requirements.txt")
        return 1

    # Smoke test Typst compilation with exam_base.typ (in-memory source within repo root)
    import typst

    smoke_typ = (
        '#import "/templates/exam_base.typ": exam_doc\n'
        '#show: exam_doc.with(paper_id: "TEST", timestamp: "20261206-0000", title: "环境自检", '
        'paper_mode: "exam", difficulty: "L1", difficulty_label: "基础概念与直觉", '
        'duration_minutes: 30, total_score: 10, question_count: 1)\n'
        '*1.* 计算 $display(lim_(x -> 0) (sin x)/x) = 1$。\n'
    )
    with tempfile.TemporaryDirectory() as tmp:
        pdf_file = Path(tmp) / "smoke.pdf"
        typst.compile(smoke_typ.encode("utf-8"), output=str(pdf_file), root=str(repo_root))
        size = pdf_file.stat().st_size
        print(f"  [OK] Typst smoke PDF compiled ({size} bytes)")

    print("\nAll checks passed. Ready to study!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
