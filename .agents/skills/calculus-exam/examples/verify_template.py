"""
Template for `src/<paper>/verify.py`.
Copy and adapt assertions for every problem in the paper before running `build_paper.py`.
"""

import math
import numpy as np
from scipy import optimize
import sympy as sp

x, t, a, b = sp.symbols("x t a b", real=True)


def assert_equivalent_options(opts, target, variable, correct):
    """Require a unique correct choice and pairwise distinct asymptotic heads."""
    assert len(opts) == 4
    heads = [sp.simplify(value.as_leading_term(variable)) for value in opts.values()]
    assert len(set(heads)) == 4, f"Equivalent distractors found: {opts}"
    ratios = {key: sp.limit(value / target, variable, 0) for key, value in opts.items()}
    assert [key for key, value in ratios.items() if value == 1] == [correct]
    return ratios


def verify_mcq_example():
    """Verify unique correct answer AND ensure all 4 options are mathematically distinct."""
    opts = {
        "A": 1 - sp.cos(x),
        "B": sp.ln(1 + x**2) + x**3,
        "C": sp.tan(x) - sp.sin(x),
        "D": (sp.exp(x) - 1 - x) / 2,
    }
    assert_equivalent_options(opts, x**2, x, "B")


def verify_integral_example():
    """Verify definite/indefinite integral symbolically + numerically."""
    integrand = x * sp.exp(x**2)
    sym_res = sp.simplify(sp.integrate(integrand, (x, 0, 1)))
    assert sym_res == (sp.E - 1) / 2
    num_grid = np.linspace(0, 1, 10001)
    num_res = np.trapezoid(num_grid * np.exp(num_grid**2), num_grid)
    assert abs(float(sym_res.evalf()) - num_res) < 1e-6


if __name__ == "__main__":
    verify_mcq_example()
    verify_integral_example()
    print("=== ALL CHECKS PASSED ===")
