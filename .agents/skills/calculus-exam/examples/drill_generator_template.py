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
import sympy as sp

x = sp.Symbol("x", real=True)


def generate_derivative_def_drill(n_target: int = 100) -> list[dict]:
    """Generate n_target distinct derivative-definition limit drills:
    lim_{h->0} (f(x0 + a*h) - f(x0 + b*h)) / (c*h) given f'(x0) = k.
    """
    items = []
    seen = set()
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
                    # Symbolic verification on f(t) = k * t
                    h = sp.Symbol("h", real=True)
                    ans = sp.limit((k * (1 + a * h) - k * (1 + b * h)) / (c * h), h, 0)
                    assert ans == sp.Rational(k * (a - b), c)
                    items.append({"a": a, "b": b, "c": c, "k": k, "ans": sp.latex(ans), "ans_typst": str(ans)})
                    if len(items) >= n_target:
                        return items
    return items


if __name__ == "__main__":
    sample = generate_derivative_def_drill(20)
    print(f"Generated and verified {len(sample)} drill items. First item: {sample[0]}")
