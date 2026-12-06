"""
Paper 02 Formal & Numerical Verification Script
Difficulty: [L2 · 考研基础巩固]
Topic: 函数、极限、连续与一元微分学基础巩固
"""

import math
from scipy import optimize
import sympy as sp

x, t, a, b, h = sp.symbols("x t a b h", real=True)


def verify_q1():
    """Q1: Which infinitesimal is equivalent to x^2 as x -> 0? Option B: ln(1 + x^2) + x^3."""
    opts = {
        "A": 1 - sp.cos(x),
        "B": sp.ln(1 + x**2) + x**3,
        "C": sp.tan(x) - sp.sin(x),
        "D": (sp.exp(x) - 1 - x) / 2,
    }
    ratios = {k: sp.limit(v / x**2, x, 0) for k, v in opts.items()}
    assert ratios["B"] == 1
    assert ratios["A"] == sp.Rational(1, 2)
    assert ratios["C"] == 0
    assert ratios["D"] == sp.Rational(1, 4)
    assert len(set(ratios.values())) == 4, f"Equivalent distractors: {ratios}"
    assert sum(value == 1 for value in ratios.values()) == 1
    print(f"[Q1 PASS] ratios wrt x^2: {ratios}")


def verify_q2():
    """Q2: Discontinuities of f(x) = (x^2 - 1) / (x * (x - 1))."""
    f = (x**2 - 1) / (x * (x - 1))
    lim_1 = sp.limit(f, x, 1)
    lim_0_plus = sp.limit(f, x, 0, "+")
    lim_0_minus = sp.limit(f, x, 0, "-")
    assert lim_1 == 2  # removable
    assert lim_0_plus == sp.oo and lim_0_minus == -sp.oo  # infinite
    print(f"[Q2 PASS] x=1 limit={lim_1} (removable); x=0 limits=({lim_0_minus}, {lim_0_plus}) (infinite)")


def verify_q3():
    """Q3: Derivative definition limit for f'(1) = 2: lim_{h->0} (f(1+2h) - f(1-h))/h = 3*f'(1) = 6."""
    # Test on two sample differentiable functions with f'(1) = 2
    samples = [2 * x, x**2 + 1]
    for fn in samples:
        assert sp.diff(fn, x).subs(x, 1) == 2
        val = sp.limit((fn.subs(x, 1 + 2 * h) - fn.subs(x, 1 - h)) / h, h, 0)
        assert val == 6
    print("[Q3 PASS] Derivative definition limit = 6 verified.")


def verify_q4():
    """Q4: Extrema of f(x) = x^3 - 3x^2 - 9x + 5."""
    f = x**3 - 3 * x**2 - 9 * x + 5
    fp = sp.diff(f, x)
    fpp = sp.diff(fp, x)
    crit = sorted(sp.solve(fp, x))
    assert crit == [-1, 3]
    assert fpp.subs(x, -1) < 0  # local max
    assert fpp.subs(x, 3) > 0   # local min
    print(f"[Q4 PASS] Local max at x=-1 (f={f.subs(x,-1)}), local min at x=3 (f={f.subs(x,3)})")


def verify_q5():
    """Q5: Asymptotes of y = (2x^2 + 1) / (x - 1)."""
    y = (2 * x**2 + 1) / (x - 1)
    assert sp.limit(y, x, 1, "+") == sp.oo
    assert sp.limit(y, x, 1, "-") == -sp.oo
    k = sp.limit(y / x, x, sp.oo)
    b_val = sp.limit(y - k * x, x, sp.oo)
    assert (k, b_val) == (2, 2)
    assert (sp.limit(y / x, x, -sp.oo), sp.limit(y - k * x, x, -sp.oo)) == (2, 2)
    print(f"[Q5 PASS] Vertical x=1; oblique y = {k}x + {b_val}")


def verify_q6():
    """Q6: lim_{x->oo} (1 + 2/x)^(3x) = e^6."""
    lim = sp.limit((1 + 2 / x) ** (3 * x), x, sp.oo)
    assert lim == sp.exp(6)
    print(f"[Q6 PASS] limit = {lim}")


def verify_q7():
    """Q7: lim_{x->0} (e^x - 1 - x) / x^2 = 1/2."""
    lim = sp.limit((sp.exp(x) - 1 - x) / x**2, x, 0)
    assert lim == sp.Rational(1, 2)
    print(f"[Q7 PASS] limit = {lim}")


def verify_q8():
    """Q8: Implicit curve x^2 + xy + y^2 = 7 at (1, 2) => dy/dx = -4/5."""
    y_sym = sp.Function("y")(x)
    eq = x**2 + x * y_sym + y_sym**2 - 7
    assert (1**2 + 1 * 2 + 2**2) == 7
    deq = sp.diff(eq, x)
    yp = sp.solve(deq, sp.diff(y_sym, x))[0]
    slope = yp.subs({x: 1, y_sym: 2})
    assert slope == sp.Rational(-4, 5)
    print(f"[Q8 PASS] slope at (1,2) = {slope}")


def verify_q9():
    """Q9: f(x) = x * e^(2x), f''(0) = 4."""
    f = x * sp.exp(2 * x)
    d2 = sp.diff(f, x, 2).subs(x, 0)
    assert d2 == 4
    print(f"[Q9 PASS] f''(0) = {d2}")


def verify_q10():
    """
    Q10:
    (1) lim_{x->1} (sqrt(x) - 1) / (x^(1/3) - 1) = 3/2
    (2) lim_{x->0} (sin(x) - x*cos(x)) / x^3 = 1/3
    """
    lim1 = sp.limit((sp.sqrt(x) - 1) / (sp.cbrt(x) - 1), x, 1)
    lim2 = sp.limit((sp.sin(x) - x * sp.cos(x)) / x**3, x, 0)
    assert lim1 == sp.Rational(3, 2)
    assert lim2 == sp.Rational(1, 3)
    print(f"[Q10 PASS] (1) {lim1}, (2) {lim2}")


def verify_q11():
    """
    Q11: Piecewise f(x) = x^2 + ax + b (x >= 0); sin(2x) + 1 (x < 0).
    (1) Continuous at x=0 => b = 1.
    (2) Differentiable at x=0 => a = 2, b = 1, f'(0) = 2.
    """
    f_right = x**2 + a * x + b
    f_left = sp.sin(2 * x) + 1
    lim_l = sp.limit(f_left, x, 0, "-")
    val_0 = f_right.subs(x, 0)
    b_sol = sp.solve(val_0 - lim_l, b)[0]
    assert b_sol == 1

    d_left = sp.limit((f_left - lim_l) / x, x, 0, "-")
    d_right = sp.limit((f_right.subs(b, b_sol) - lim_l) / x, x, 0, "+")
    a_sol = sp.solve(d_right - d_left, a)[0]
    assert a_sol == 2 and d_left == 2
    print(f"[Q11 PASS] b={b_sol}, a={a_sol}, f'(0)={d_left}")


def verify_q12():
    """
    Q12: Parametric x = t^2 + 1, y = t^3 - 3t (t > 0).
    (1) dy/dx = 3(t^2 - 1)/(2t), d^2y/dx^2 = 3(t^2 + 1)/(4t^3).
    (2) Tangent line at t=2: 9x - 4y - 37 = 0.
    """
    xt = t**2 + 1
    yt = t**3 - 3 * t
    dxdt = sp.diff(xt, t)
    dydt = sp.diff(yt, t)
    dydx = sp.simplify(dydt / dxdt)
    d2ydx2 = sp.simplify(sp.diff(dydx, t) / dxdt)
    assert sp.simplify(dydx - 3 * (t**2 - 1) / (2 * t)) == 0
    assert sp.simplify(d2ydx2 - 3 * (t**2 + 1) / (4 * t**3)) == 0

    x0 = xt.subs(t, 2)
    y0 = yt.subs(t, 2)
    k = dydx.subs(t, 2)
    assert (x0, y0, k) == (5, 2, sp.Rational(9, 4))
    line_std = sp.simplify(4 * (y_val := k * (x - x0) + y0) - (9 * x - 37))
    assert line_std == 0
    print(f"[Q12 PASS] dy/dx={dydx}, d2y/dx2={d2ydx2}, at t=2: ({x0}, {y0}), slope={k}, 9x-4y-37=0")


def verify_q13():
    """Q13: f(x) = x^4 - 4x^3: monotonicity, extrema (trap: x=0 not extremum!), concavity, inflection points."""
    f = x**4 - 4 * x**3
    fp = sp.diff(f, x)
    fpp = sp.diff(fp, x)
    crit = sorted(sp.solve(fp, x))
    inf_x = sorted(sp.solve(fpp, x))
    assert crit == [0, 3]
    assert inf_x == [0, 2]
    # Check x=0 is not extremum (f' <= 0 on both sides of 0)
    assert fp.subs(x, -0.5) < 0 and fp.subs(x, 0.5) < 0
    # Check x=3 is min
    assert fp.subs(x, 2.5) < 0 and fp.subs(x, 3.5) > 0
    assert f.subs(x, 3) == -27
    # Check concavity signs around 0 and 2
    assert fpp.subs(x, -0.5) > 0 and fpp.subs(x, 1) < 0 and fpp.subs(x, 2.5) > 0
    assert (f.subs(x, 0), f.subs(x, 2)) == (0, -16)
    print("[Q13 PASS] Stationary non-extremum at x=0, min at (3, -27), inflection points (0, 0) & (2, -16)")


def verify_q14():
    """
    Q14:
    (1) Unique real root of x^5 + x - 1 = 0 in (0, 1).
    (2) Rolle's theorem on g(x) = f(x) - x^2 => exists xi in (0, 1) with f'(xi) = 2*xi.
    """
    g = x**5 + x - 1
    assert g.subs(x, 0) == -1 and g.subs(x, 1) == 1
    gp = sp.diff(g, x)
    # 5x^4 + 1 > 0 everywhere
    assert sp.minimum(gp, x, sp.Interval(0, 1)) == 1
    root = optimize.brentq(lambda u: u**5 + u - 1, 0.0, 1.0)
    assert 0.0 < root < 1.0

    # Verify (2) numerically on sample functions f in C[0,1] cap D(0,1) with f(0)=0, f(1)=1
    samples = [
        (lambda u: u, lambda u: 1.0),
        (lambda u: u**3, lambda u: 3 * u**2),
        (lambda u: math.sin(math.pi * u / 2), lambda u: (math.pi / 2) * math.cos(math.pi * u / 2)),
    ]
    for fn, dfn in samples:
        xi = optimize.brentq(lambda u: dfn(u) - 2 * u, 1e-9, 1 - 1e-9)
        assert 0.0 < xi < 1.0
    print(f"[Q14 PASS] Unique root at ~{root:.6f}; Rolle claim f'(xi)=2*xi verified on test functions.")


if __name__ == "__main__":
    print("=== Running Paper 02 (L2) Formal Verification ===")
    verify_q1()
    verify_q2()
    verify_q3()
    verify_q4()
    verify_q5()
    verify_q6()
    verify_q7()
    verify_q8()
    verify_q9()
    verify_q10()
    verify_q11()
    verify_q12()
    verify_q13()
    verify_q14()
    print("=== ALL 14 PROBLEMS VERIFIED SUCCESSFULLY ===")
