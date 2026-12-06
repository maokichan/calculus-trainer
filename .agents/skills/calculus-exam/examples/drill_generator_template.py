"""
Reference pattern for generating a high-volume `drill` pack (e.g. 50 or 100 questions
of one focused question type) programmatically with SymPy verification + Typst export.

Usage pattern for an agent creating `D01_YYYYMMDD-HHMM_[L2]_百题专项`:
1. Parameterize the target problem family (avoid duplicate expressions).
2. Compute and assert every single answer symbolically in SymPy.
3. Emit `试卷.typ`, `答案与解析.typ`, `verify.py`, and `meta.json` (`paper_mode: "drill"`).
4. Run `python scripts/build_paper.py --paper D01`.
"""

import json
from pathlib import Path
import argparse
import shutil
import sympy as sp

x = sp.Symbol("x", real=True)


def generate_derivative_def_drill(n_target: int = 100) -> list[dict]:
    """Generate n_target distinct derivative-definition limit drills:
    lim_{h->0} (f(x0 + a*h) - f(x0 + b*h)) / (c*h) given f'(x0) = k.
    """
    if type(n_target) is not int or n_target < 1:
        raise ValueError("n_target must be a positive integer")
    items = []
    seen = set()
    h = sp.Symbol("h", real=True)
    for a in [1, 2, 3, -1, -2, 4, -3]:
        for b in [0, 1, -1, 2, -2, 3]:
            for c in [1, 2, 3, -1, 4]:
                for k in [1, 2, 3, -2, 4]:
                    if a == b:
                        continue
                    key = (a, b, c, k)
                    if key in seen:
                        continue
                    seen.add(key)
                    # Cancel the removable singularity exactly, rather than invoke the
                    # general limit solver 100 times. Check a nonlinear sample too:
                    # f(t) = k*t + (t-1)^2 has f'(1) = k.
                    quotient = (k * (1 + a * h) + (a * h)**2
                                - k * (1 + b * h) - (b * h)**2) / (c * h)
                    ans = sp.cancel(quotient).subs(h, 0)
                    assert ans == sp.Rational(k * (a - b), c)
                    items.append({"a": a, "b": b, "c": c, "k": k, "ans": sp.latex(ans), "ans_typst": str(ans)})
                    if len(items) >= n_target:
                        return items
    raise ValueError(f"Requested {n_target} distinct questions, but only {len(items)} are available")


def write_drill(output_dir: Path, meta: dict) -> None:
    """Export a repeatable drill; keep this script as src/<paper>/generate.py."""
    items = generate_derivative_def_drill(meta["question_count"])
    output_dir.mkdir(parents=True, exist_ok=True)
    generator = output_dir / "generate.py"
    if generator.resolve() != Path(__file__).resolve():
        shutil.copyfile(__file__, generator)
    header_args = "\n".join(
        f"  {key}: {json.dumps(value, ensure_ascii=False)},"
        for key, value in {
            "paper_id": meta["id"], "timestamp": meta["timestamp"], "title": meta["title"],
            "paper_mode": "drill", "difficulty": meta["difficulty"],
            "difficulty_label": meta["difficulty_label"],
            "duration_minutes": meta["duration_minutes"], "question_count": len(items),
        }.items()
    )
    for name, template, function in (("试卷", "exam_base", "exam_doc"),
                                      ("答案与解析", "solution_base", "solution_doc")):
        content = f'#import "../../templates/{template}.typ": {function}\n\n#show: {function}.with(\n{header_args}\n)\n\n'
        for index, item in enumerate(items, 1):
            a, b, c, k = (item[key] for key in ("a", "b", "c", "k"))
            if name == "试卷":
                content += (f"*{index}.* 已知 $f'(1) = {k}$，求 "
                            f"$lim_(h -> 0) (f(1 + ({a})h) - f(1 + ({b})h))/(({c})h)$。\n\n")
            else:
                content += f"*{index}.* 由导数定义，极限为 $({k}) (({a}) - ({b}))/({c}) = {item['ans_typst']}$。\n\n"
        (output_dir / f"{name}.typ").write_text(content, encoding="utf-8")
    (output_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "verify.py").write_text(
        'import json\nfrom pathlib import Path\nfrom generate import generate_derivative_def_drill\n\n'
        'if __name__ == "__main__":\n'
        '    meta = json.loads(Path(__file__).with_name("meta.json").read_text(encoding="utf-8"))\n'
        '    items = generate_derivative_def_drill(meta["question_count"])\n'
        '    assert len(items) == meta["question_count"]\n'
        '    print(f"Verified {len(items)} distinct derivative-definition questions.")\n', encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a repeatable, verified derivative-definition drill")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--count", type=int, help="Override meta.json question_count")
    args = parser.parse_args()
    meta_file = args.output_dir / "meta.json"
    if not meta_file.exists():
        parser.error("Create meta.json in --output-dir first; paper_mode must be drill")
    metadata = json.loads(meta_file.read_text(encoding="utf-8"))
    if metadata["paper_mode"] != "drill":
        parser.error("paper_mode must be drill")
    if args.count is not None:
        metadata["question_count"] = args.count
    write_drill(args.output_dir, metadata)
    print(f"Generated and verified {metadata['question_count']} questions in {args.output_dir}")
