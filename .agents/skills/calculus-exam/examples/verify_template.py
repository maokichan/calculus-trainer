"""
Template for `src/<paper>/verify.py`.
Copy and adapt assertions for every problem in the paper before running `build_paper.py`.
"""

import math
import numpy as np
from scipy import optimize
import sympy as sp

x, t, a, b = sp.symbols("x t a b", real=True)


def verify_mcq_example():
    """Verify unique correct answer AND ensure all 4 options are mathematically distinct."""
    opts = {
        "A": sp.limit((1 - sp.cos(x)) / x**2, x, 0),
        "B": sp.limit((sp.ln(1 + x**2) + x**3) / x**2, x, 0),
        "C": sp.limit((sp.tan(x) - sp.sin(x)) / x**2, x, 0),
        "D": sp.limit((sp.exp(x) - 1 - x) / (2 * x**2), x, 0),
    }
    assert opts["B"] == 1
    assert len(set(opts.values())) == 4, f"Duplicate option values found: {opts}"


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
