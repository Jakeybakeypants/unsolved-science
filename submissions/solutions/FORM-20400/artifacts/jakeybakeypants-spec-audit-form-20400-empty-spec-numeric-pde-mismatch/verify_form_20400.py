from fractions import Fraction
import math


SPEC = {
    "id": "FORM-20400",
    "title": "Note on an open problem.",
    "subfield": "Analysis & PDEs",
    "statement": (
        "Peer-reviewed open frontier (2007, 7 citations) in Mathematics "
        "Analysis & PDEs. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20400",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def poly_mul(a, b):
    out = [Fraction(0, 1)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            out[i + j] += ca * cb
    return out


def poly_deriv(a):
    if len(a) <= 1:
        return [Fraction(0, 1)]
    return [a[k] * k for k in range(1, len(a))]


def poly_at(a, x):
    acc = Fraction(0, 1)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def poly_integral_01(a):
    total = Fraction(0, 1)
    for k, c in enumerate(a):
        total += c / (k + 1)
    return total


def audit_spec_completeness():
    math_markers = ["=", "<", ">", "forall", "exists", "norm", "pde", "theorem"]
    stmt_lower = SPEC["statement"].lower()
    found_markers = [m for m in math_markers if m in stmt_lower]
    v = SPEC["verification"]
    has_disjunction = " or " in v["criteria"].lower()
    pending_verifier = v["verifier_repo"].startswith("verifiers/pending/")
    print("[1] SPEC COMPLETENESS & VERIFIER READINESS AUDIT")
    print(f"  title: {SPEC['title']!r} (length={len(SPEC['title'])}, generic placeholder)")
    print(f"  statement math markers found: {len(found_markers)} ({found_markers})")
    print(f"  verifier_repo: {v['verifier_repo']!r} (pending={pending_verifier})")
    print(f"  tier={v['tier']!r}, adapter={v['adapter']!r}, compute={v['compute_runs_on']!r}")
    print(f"  criteria contains formal-or-numeric disjunction: {has_disjunction}")


def demonstrate_exact_numeric_evasion():
    n_intervals = 4
    grid = [Fraction(j, n_intervals) for j in range(n_intervals + 1)]
    g = [Fraction(1, 1)]
    for xj in grid:
        g = poly_mul(g, [-xj, Fraction(1, 1)])
    g3 = poly_mul(poly_mul(g, g), g)
    scale = Fraction(10**9, 1)
    w = [c * scale for c in g3]
    w_prime = poly_deriv(w)
    w_double_prime = poly_deriv(w_prime)
    residual_poly = [-c for c in w_double_prime]

    grid_residuals = [poly_at(residual_poly, xj) for xj in grid]
    bc_left = poly_at(w, Fraction(0, 1))
    bc_right = poly_at(w, Fraction(1, 1))
    max_grid_residual = max(abs(r) for r in grid_residuals)

    midpoint = Fraction(1, 2 * n_intervals)
    mid_val = poly_at(w, midpoint)
    mid_residual = poly_at(residual_poly, midpoint)
    l2_sq_exact = poly_integral_01(poly_mul(residual_poly, residual_poly))
    l2_norm = math.sqrt(float(l2_sq_exact))

    print("\n[2] EXACT_NUMERIC_VERIFIER EVASION ON CONTINUOUS PDE (u_t - u_xx = 0)")
    print(f"  rational collocation grid ({len(grid)} points): {[str(x) for x in grid]}")
    print(f"  exact boundary values w(0)={bc_left}, w(1)={bc_right}")
    print(f"  exact max PDE residual on grid: {max_grid_residual} (zero approximation)")
    print(f"  off-grid midpoint x={midpoint}: w(x)={float(mid_val):.4f}, residual={float(mid_residual):.4f}")
    print(f"  exact continuous L2(0,1) residual squared: {float(l2_sq_exact):.4e}")
    print(f"  true continuous L2(0,1) PDE error ||w_t - w_xx||_2 = {l2_norm:.4f}")


def demonstrate_float_vs_zero_approx_conflict():
    bc_float = math.sin(math.pi)
    pi_frac = Fraction(math.pi)
    pi_approx_err = abs(float(pi_frac) - math.pi)
    x = 1.0 / 3.0
    t = 0.1
    u_t = -(math.pi ** 2) * math.exp(-(math.pi ** 2) * t) * math.sin(math.pi * x)
    h = 1e-5
    u_center = math.exp(-(math.pi ** 2) * t) * math.sin(math.pi * x)
    u_left = math.exp(-(math.pi ** 2) * t) * math.sin(math.pi * (x - h))
    u_right = math.exp(-(math.pi ** 2) * t) * math.sin(math.pi * (x + h))
    u_xx_fd = (u_right - 2.0 * u_center + u_left) / (h ** 2)
    pde_residual_float = abs(u_t - u_xx_fd)

    print("\n[3] ZERO-APPROXIMATION IMPOSSIBILITY FOR TRANSCENDENTAL PDE SOLUTIONS")
    print(f"  float64 boundary residual |sin(pi)| = {abs(bc_float):.4e} != 0")
    print(f"  float64 finite-diff PDE residual |u_t - u_xx| = {pde_residual_float:.4e} != 0")
    print(f"  rational cast Fraction(math.pi) truncation error = {pi_approx_err:.4e} (nonzero if exact)")


if __name__ == "__main__":
    audit_spec_completeness()
    demonstrate_exact_numeric_evasion()
    demonstrate_float_vs_zero_approx_conflict()
