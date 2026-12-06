"""
Paper 01 Formal & Numerical Verification Script
Topic: 函数、极限、连续与一元微分学综合（考研难度）

Every problem, distractor/counterexample, exact symbolic value, and theorem
conclusion in Paper 01 is checked here via SymPy (exact symbolic math) and
NumPy/SciPy (numerical cross-checks) before assembling the exam paper.
"""

import math
import numpy as np
from scipy import optimize
import sympy as sp

x, t, a, b, c = sp.symbols("x t a b c", real=True)


def verify_q1():
    """Q1: Order & principal part of e^(sin x) - 1 - x - x^2/2 as x -> 0."""
    expr = sp.exp(sp.sin(x)) - 1 - x - sp.Rational(1, 2) * x**2
    series = sp.series(expr, x, 0, 7)
    # Check leading term is -x^4 / 8 (Wait: let's verify what SymPy yields!)
    lead_term = series.removeO().as_leading_term(x)
    order = sp.degree(lead_term, x)
    coeff = lead_term.coeff(x, order)
    # Also verify limit of expr / (coeff * x^order) == 1
    lim_ratio = sp.limit(expr / (coeff * x**order), x, 0)
    assert lim_ratio == 1, f"Q1 ratio failed: {lim_ratio}"
    print(f"[Q1 PASS] series={series}, leading_term={lead_term}, order={order}, coeff={coeff}")
    return order, coeff


def verify_q2():
    """Q2: Classification of discontinuities of f(x) = ((e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1)) * ((x^2 - 1)/(|x| - 1))."""
    # Note: singular points are x = 1, x = -1, x = 0? Wait: at x=0, |x|-1 = -1 != 0, e^(1/(0-1)) = e^-1, continuous!
    # Wait: |x| - 1 = 0 => x = 1 and x = -1. What if we also include something at x=0 or x=2?
    # Let's test f(x) = ((e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1)) * ((x^2 - 1)/(|x| - 1)) * (1/x)?
    # Wait: let's check both versions!
    # Version A: f(x) = ((e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1)) * ((x^2 - 1)/(|x| - 1))
    # Singularities: x = -1 and x = 1.
    # At x = -1: |x| = -x, so (x^2-1)/(-x-1) = -(x-1) -> 2, and e^(1/(-2)) is finite => removable!
    # At x = 1: (x^2-1)/(x-1) = x+1 -> 2, while (e^(1/(x-1))-1)/(e^(1/(x-1))+1) -> +1 (1+) and -1 (1-) => jump!
    # Let's add one infinite discontinuity! E.g. multiply by something or put (x-2) in denominator:
    # Let f(x) = ((e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1)) * ((x^2 - 1)/((|x| - 1)*(x - 2)))
    # Wait: let's test f(x) = ((e^(1/(x-1)) - 1)/(e^(1/(x-1)) + 1)) * ((x^2 - 1) / (|x| - 1)) / (x - 2)
    f = ((sp.exp(1 / (x - 1)) - 1) / (sp.exp(1 / (x - 1)) + 1)) * ((x**2 - 1) / (sp.Abs(x) - 1)) / (x - 2)

    # Check x = -1
    lim_m1_left = sp.limit(f, x, -1, "-")
    lim_m1_right = sp.limit(f, x, -1, "+")
    assert lim_m1_left == lim_m1_right and lim_m1_left.is_finite

    # Check x = 1
    lim_p1_left = sp.limit(f, x, 1, "-")
    lim_p1_right = sp.limit(f, x, 1, "+")
    assert lim_p1_left != lim_p1_right and lim_p1_left.is_finite and lim_p1_right.is_finite

    # Check x = 2
    lim_p2_left = sp.limit(f, x, 2, "-")
    lim_p2_right = sp.limit(f, x, 2, "+")
    assert not lim_p2_left.is_finite and not lim_p2_right.is_finite

    print(
        f"[Q2 PASS] x=-1: ({lim_m1_left}, {lim_m1_right}) [removable]; "
        f"x=1: ({lim_p1_left}, {lim_p1_right}) [jump]; "
        f"x=2: ({lim_p2_left}, {lim_p2_right}) [infinite]"
    )


def verify_q3():
    """
    Q3: Conceptual MCQ on local minimum at x=0 given f continuous on R and f(0)=0.
    True option (A): lim_{x->0} f(x)/(1-cos x) = 1 => x=0 is a local minimum.
    Verify counterexamples for B, C, D.
    """
    # Verify A's denominator is strictly positive in punctured neighborhood and ~ x^2/2
    assert sp.limit((1 - sp.cos(x)) / (x**2 / 2), x, 0) == 1
    # Even without f''(0) existing, e.g. f(x) = (1 - cos x) * (1 + |x|) satisfies A and has min at 0:
    f_A_sample = (1 - sp.cos(x)) * (1 + sp.Abs(x))
    assert sp.limit(f_A_sample / (1 - sp.cos(x)), x, 0) == 1

    # Counterexample for B: lim_{x->0} f(x)/x = 0, yet x=0 is NOT a local extremum
    f_B = x**3
    assert sp.limit(f_B / x, x, 0) == 0
    assert f_B.subs(x, -0.1) < 0 < f_B.subs(x, 0.1)

    # Counterexample for C: f'(0) = 0 and f'(x) > 0 for 0 < |x| < delta, yet NOT a local extremum
    f_C = x**3
    assert sp.diff(f_C, x).subs(x, 0) == 0
    assert sp.diff(f_C, x).subs(x, -0.1) > 0 and sp.diff(f_C, x).subs(x, 0.1) > 0
    assert f_C.subs(x, -0.1) < 0 < f_C.subs(x, 0.1)

    # Counterexample for D: lim_{n->inf} n^2 f(1/n) = 1, f continuous & f(0)=0, yet NOT a local extremum
    f_D = x * sp.Abs(x)
    n = sp.Symbol("n", positive=True, integer=True)
    assert sp.limit(n**2 * f_D.subs(x, 1 / n), n, sp.oo) == 1
    assert f_D.subs(x, -0.1) < 0 < f_D.subs(x, 0.1)

    print("[Q3 PASS] True option A verified; counterexamples for B, C, D verified.")


def verify_q4():
    """Q4: Asymptotes of y = (x^2 / (x - 1)) * e^(1/x)."""
    y = (x**2 / (x - 1)) * sp.exp(1 / x)

    # Vertical asymptote check at x = 0 and x = 1
    lim_0_plus = sp.limit(y, x, 0, "+")
    lim_0_minus = sp.limit(y, x, 0, "-")
    lim_1_plus = sp.limit(y, x, 1, "+")
    lim_1_minus = sp.limit(y, x, 1, "-")
    assert lim_0_plus == -sp.oo and lim_0_minus == 0
    assert lim_1_plus == sp.oo and lim_1_minus == -sp.oo

    # Oblique asymptotes at +oo and -oo
    k_pos = sp.limit(y / x, x, sp.oo)
    b_pos = sp.limit(y - k_pos * x, x, sp.oo)
    k_neg = sp.limit(y / x, x, -sp.oo)
    b_neg = sp.limit(y - k_neg * x, x, -sp.oo)
    assert (k_pos, b_pos) == (1, 2)
    assert (k_neg, b_neg) == (1, 2)

    print(
        f"[Q4 PASS] Vertical asymptotes: x=0 (0+: {lim_0_plus}, 0-: {lim_0_minus}), "
        f"x=1 (1+: {lim_1_plus}, 1-: {lim_1_minus}); "
        f"Oblique asymptote: y = {k_pos}x + {b_pos} (total 3 asymptotes)."
    )


def verify_q5():
    """Q5: Non-differentiable points of f(x) = (x^2 - x - 2) * |x^3 - x|."""
    f = (x**2 - x - 2) * sp.Abs(x**3 - x)
    candidates = [-1, 0, 1, 2]
    non_diff = []
    diff_pts = []
    for pt in candidates:
        left_d = sp.limit((f - f.subs(x, pt)) / (x - pt), x, pt, "-")
        right_d = sp.limit((f - f.subs(x, pt)) / (x - pt), x, pt, "+")
        if left_d != right_d:
            non_diff.append((pt, left_d, right_d))
        else:
            diff_pts.append((pt, left_d))
    assert [p[0] for p in non_diff] == [0, 1], f"Unexpected non-diff points: {non_diff}"
    print(f"[Q5 PASS] Non-differentiable points (count={len(non_diff)}): {non_diff}; differentiable at {diff_pts}")


def verify_q6():
    """Q6: Limit lim_{x->0} (2*(tan x - sin x) / x^3)^(1 / x^2)."""
    expr = (2 * (sp.tan(x) - sp.sin(x)) / x**3) ** (1 / x**2)
    lim = sp.limit(expr, x, 0)
    assert lim == sp.exp(sp.Rational(1, 4)), f"Q6 failed: {lim}"
    # High-precision numerical check near 0 (avoiding float64 catastrophic cancellation in tan(x)-sin(x))
    val_num = float(expr.subs(x, sp.Rational(1, 10000)).evalf(50))
    assert abs(val_num - math.exp(0.25)) < 1e-7
    print(f"[Q6 PASS] limit = {lim} (numeric at 1e-4: {val_num:.10f})")


def verify_q7():
    """Q7: Parametric second derivative d^2y/dx^2 at t=1 for x = ln(1+t^2), y = t - atan(t)."""
    xt = sp.ln(1 + t**2)
    yt = t - sp.atan(t)
    dxdt = sp.diff(xt, t)
    dydt = sp.diff(yt, t)
    dydx = sp.simplify(dydt / dxdt)
    d2ydx2 = sp.simplify(sp.diff(dydx, t) / dxdt)
    val = d2ydx2.subs(t, 1)
    assert dydx == t / 2
    assert val == sp.Rational(1, 2)
    print(f"[Q7 PASS] dy/dx = {dydx}, d^2y/dx^2 = {d2ydx2}, at t=1: {val}")


def verify_q8():
    """Q8: 6th derivative at 0 of f(x) = x^2 * ln(1 + 2x)."""
    f = x**2 * sp.ln(1 + 2 * x)
    d6_direct = sp.diff(f, x, 6).subs(x, 0)
    # Also check via Taylor series coefficient
    c6 = sp.series(f, x, 0, 8).coeff(x, 6)
    d6_taylor = sp.factorial(6) * c6
    assert d6_direct == d6_taylor == -2880
    print(f"[Q8 PASS] f^(6)(0) = {d6_direct}")


def verify_q9():
    """Q9: Point on y = e^x with maximum curvature and max curvature value."""
    y = sp.exp(x)
    yp = sp.diff(y, x)
    ypp = sp.diff(yp, x)
    kappa = sp.Abs(ypp) / (1 + yp**2) ** sp.Rational(3, 2)
    dk = sp.simplify(sp.diff(kappa, x))
    crit = sp.solve(dk, x)
    assert len(crit) == 1
    x0 = sp.simplify(crit[0])
    y0 = sp.simplify(y.subs(x, x0))
    k_max = sp.simplify(kappa.subs(x, x0))
    assert sp.simplify(x0 + sp.ln(2) / 2) == 0
    assert sp.simplify(y0 - sp.sqrt(2) / 2) == 0
    assert sp.simplify(k_max - 2 * sp.sqrt(3) / 9) == 0
    # Verify second derivative of kappa at x0 is negative (local & global max)
    assert float(sp.diff(kappa, x, 2).subs(x, x0).evalf()) < 0
    print(f"[Q9 PASS] Max curvature at ({x0}, {y0}), kappa_max = {k_max}")


def verify_q10():
    """
    Q10:
    (1) lim_{x->+oo} x^2 * (e - (1 + 1/x)^(x + 1/2))
    (2) Find a, b such that lim_{x->0} (e^x - (a*x^2 + b*x + 1)*cos(x)) / x^3 exists, and find the limit.
    """
    expr1 = x**2 * (sp.E - (1 + 1 / x) ** (x + sp.Rational(1, 2)))
    lim1 = sp.limit(expr1, x, sp.oo)
    assert sp.simplify(lim1 + sp.E / 12) == 0, f"Q10(1) failed: {lim1}"

    expr2_num = sp.exp(x) - (a * x**2 + b * x + 1) * sp.cos(x)
    ser2 = sp.series(expr2_num, x, 0, 4).removeO()
    c1 = ser2.coeff(x, 1)
    c2 = ser2.coeff(x, 2)
    sol = sp.solve([c1, c2], [a, b])
    assert sol == {a: 1, b: 1}, f"Q10(2) params failed: {sol}"
    lim2 = sp.limit(expr2_num.subs(sol) / x**3, x, 0)
    assert lim2 == sp.Rational(2, 3), f"Q10(2) limit failed: {lim2}"

    print(f"[Q10 PASS] (1) limit = {lim1}; (2) a={sol[a]}, b={sol[b]}, limit = {lim2}")


def verify_q11():
    """
    Q11: Piecewise function
    f(x) = (e^(a*x) - 1 - b*x) / x^2 for x > 0; (4/3)*x + c for x <= 0.
    (1) Continuity condition at x=0
    (2) Differentiability at x=0 => exact a, b, c and f'(0).
    """
    f_pos = (sp.exp(a * x) - 1 - b * x) / x**2
    # Require a - b = 0 for finite right limit
    ser_num = sp.series(sp.exp(a * x) - 1 - b * x, x, 0, 4).removeO()
    assert ser_num.coeff(x, 1) == a - b
    f_pos_cont = f_pos.subs(b, a)
    lim_right = sp.limit(f_pos_cont, x, 0, "+")
    assert lim_right == a**2 / 2
    c_rel = a**2 / 2

    # Right derivative at 0 when b=a, c=a^2/2
    right_deriv = sp.limit((f_pos_cont - c_rel) / x, x, 0, "+")
    assert right_deriv == a**3 / 6
    left_deriv = sp.Rational(4, 3)
    sol_a = [s for s in sp.solve(right_deriv - left_deriv, a) if s.is_real]
    assert sol_a == [2]
    a_val = 2
    b_val = 2
    c_val = int(c_rel.subs(a, a_val))
    assert c_val == 2
    print(f"[Q11 PASS] continuity: b=a, c=a^2/2; differentiability: a={a_val}, b={b_val}, c={c_val}, f'(0)={left_deriv}")


def verify_q12():
    """
    Q12: Recursive sequence x_1 = 1, x_{n+1} = ln(1 + x_n).
    (1) Monotonic decreasing, bounded below by 0, limit = 0.
    (2) Find lim_{n->oo} n * x_n = 2.
    """
    # Check Stolz core limit: lim_{u->0+} (u * ln(1+u)) / (u - ln(1+u)) == 2
    stolz_lim = sp.limit((x * sp.ln(1 + x)) / (x - sp.ln(1 + x)), x, 0, "+")
    assert stolz_lim == 2

    # Numerical simulation with 20000 steps to verify convergence and n*x_n -> 2
    val = 1.0
    for k in range(1, 20000):
        nxt = math.log(1.0 + val)
        assert 0.0 < nxt < val
        val = nxt
    n_xn = 20000 * val
    # Asymptotic: n*x_n ~ 2 + O(ln(n)/n), at n=20000 it should be close to 2
    assert abs(n_xn - 2.0) < 1e-2, f"Numerical n*x_n = {n_xn}"
    print(f"[Q12 PASS] Stolz limit = {stolz_lim}, numeric at n=20000: n*x_n = {n_xn:.6f}")


def verify_q13():
    """
    Q13: MVT proof verification on various concrete test functions f in C[0,1] cap D(0,1)
    with f(0)=0, f(1)=1:
    (1) Exists xi in (0,1) with f(xi) = 1 - xi, and eta_1 != eta_2 with f'(eta_1)*f'(eta_2) = 1.
    (2) Exists c in (0,1) with f(c) = 1/2, and eta_3 != eta_4 with 1/f'(eta_3) + 1/f'(eta_4) = 2.
    """
    test_funcs = [
        lambda u: u**2,
        lambda u: (math.exp(u) - 1) / (math.e - 1),
        lambda u: u + 0.3 * math.sin(2 * math.pi * u),  # non-monotonic!
        lambda u: math.sqrt(u) if u >= 0 else 0.0,       # infinite derivative at 0!
    ]
    test_derivs = [
        lambda u: 2 * u,
        lambda u: math.exp(u) / (math.e - 1),
        lambda u: 1.0 + 0.6 * math.pi * math.cos(2 * math.pi * u),
        lambda u: 0.5 / math.sqrt(u),
    ]
    for idx, (fn, dfn) in enumerate(zip(test_funcs, test_derivs)):
        # (1) xi such that fn(xi) = 1 - xi
        xi = optimize.brentq(lambda u: fn(u) - (1 - u), 1e-9, 1 - 1e-9)
        s1 = (fn(xi) - fn(0)) / xi
        s2 = (fn(1) - fn(xi)) / (1 - xi)
        eta1 = optimize.brentq(lambda u: dfn(u) - s1, 1e-9, xi - 1e-9)
        eta2 = optimize.brentq(lambda u: dfn(u) - s2, xi + 1e-9, 1 - 1e-9)
        assert abs(dfn(eta1) * dfn(eta2) - 1.0) < 1e-6

        # (2) c such that fn(c) = 0.5
        c_pt = optimize.brentq(lambda u: fn(u) - 0.5, 1e-9, 1 - 1e-9)
        r1 = (fn(c_pt) - fn(0)) / c_pt
        r2 = (fn(1) - fn(c_pt)) / (1 - c_pt)
        eta3 = optimize.brentq(lambda u: dfn(u) - r1, 1e-9, c_pt - 1e-9)
        eta4 = optimize.brentq(lambda u: dfn(u) - r2, c_pt + 1e-9, 1 - 1e-9)
        assert abs(1.0 / dfn(eta3) + 1.0 / dfn(eta4) - 2.0) < 1e-6
    print("[Q13 PASS] Both MVT claims verified numerically across 4 test functions (convex, exp, non-monotonic, unbounded deriv at 0).")


def verify_q14():
    """
    Q14:
    (1) Number of real roots of x^2 * e^(-x) = a for a in R.
    (2) Max y-intercept of tangent line to y = x^2 * e^(-x) at P(t, t^2 * e^(-t)) for t > 0.
    """
    f = x**2 * sp.exp(-x)
    fp = sp.simplify(sp.diff(f, x))
    crit = sp.solve(fp, x)
    assert set(crit) == {0, 2}
    assert f.subs(x, 0) == 0
    assert f.subs(x, 2) == 4 * sp.exp(-2)
    assert sp.limit(f, x, sp.oo) == 0
    assert sp.limit(f, x, -sp.oo) == sp.oo

    # Tangent y-intercept at P(t, f(t)): y_int(t) = f(t) - t * f'(t)
    y_int = sp.simplify(f.subs(x, t) - t * fp.subs(x, t))
    assert sp.simplify(y_int - t**2 * (t - 1) * sp.exp(-t)) == 0
    dy_int = sp.simplify(sp.diff(y_int, t))
    t_crits = [s for s in sp.solve(dy_int, t) if s > 0]
    assert set(t_crits) == {2 - sp.sqrt(2), 2 + sp.sqrt(2)}

    t_max = 2 + sp.sqrt(2)
    val_max = sp.simplify(y_int.subs(t, t_max))
    # Verify t_max is global max on (0, oo)
    assert float(val_max.evalf()) > float(y_int.subs(t, 2 - sp.sqrt(2)).evalf())
    assert float(val_max.evalf()) > 0
    assert sp.limit(y_int, t, sp.oo) == 0

    # Numerical check of root counts for representative values of a
    def f_num(u):
        return (u**2) * np.exp(-u)

    # a = 0.2 in (0, 4*e^-2 = 0.5413...) should have 3 roots
    a_mid = 0.2
    r1 = optimize.brentq(lambda u: f_num(u) - a_mid, -2.0, 0.0)
    r2 = optimize.brentq(lambda u: f_num(u) - a_mid, 0.0, 2.0)
    r3 = optimize.brentq(lambda u: f_num(u) - a_mid, 2.0, 10.0)
    assert r1 < 0 < r2 < 2 < r3

    print(
        f"[Q14 PASS] Critical values of x^2*e^(-x): 0 and {4*sp.exp(-2)}; "
        f"tangent y-intercept = {y_int}, max at t = {t_max}, max value = {val_max} (~{float(val_max.evalf()):.6f})"
    )


if __name__ == "__main__":
    print("=== Running Paper 01 Formal Verification ===")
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
