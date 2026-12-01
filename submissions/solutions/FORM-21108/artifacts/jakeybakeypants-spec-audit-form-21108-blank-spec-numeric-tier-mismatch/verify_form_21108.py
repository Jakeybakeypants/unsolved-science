from fractions import Fraction

SPEC = {
    "id": "FORM-21108",
    "title": "On an Open Problem of Zhang and Xu",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Analysis & PDEs",
    "statement": "Peer-reviewed open frontier (2019, 0 citations) in Mathematics › Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21108",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
        "compute_runs_on": "contributor_local",
    },
}


def poly_mul(a, b):
    out = [Fraction(0, 1)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            out[i + j] += ca * cb
    return out


def poly_deriv(p):
    if len(p) <= 1:
        return [Fraction(0, 1)]
    return [Fraction(i, 1) * p[i] for i in range(1, len(p))]


def value_at(p, x):
    acc = Fraction(0, 1)
    for coeff in reversed(p):
        acc = acc * x + coeff
    return acc


def run_audit():
    print("=== FORM-21108 Spec Audit ===")
    # 1. Statement & Verifier Spec Audit
    stmt = SPEC["statement"]
    has_math_symbols = any(ch in stmt for ch in "=<>+-*/^()[]{}0123456789")
    verifier_pending = "pending/" in SPEC["verification"]["verifier_repo"]
    disjunctive_tier = (
        SPEC["verification"]["tier"] == "tier1_formal"
        and SPEC["verification"]["adapter"] == "exact_numeric_verifier"
        and " or " in SPEC["verification"]["criteria"]
    )
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Statement contains explicit mathematical constraints/equations: {has_math_symbols}")
    print(f"Verifier repo unimplemented (pending): {verifier_pending} ({SPEC['verification']['verifier_repo']})")
    print(f"Tier-1 formal downgraded via disjunctive exact_numeric_verifier: {disjunctive_tier}")

    # 2. Quantitative Repro: Exact-Arithmetic Bypass of Universal Analysis/PDE Law
    # Consider a prototypical Analysis/PDE problem on [0, 1]: u''(x) = 0, u(0) = u(1) = 0,
    # whose unique continuous solution is u(x) = 0.
    # Any finite exact rational verifier checking nodes x_k = k / N (zero approximation!)
    # is passed identically by u_hack(x) = C * prod_{k=0..N} (x - k/N)^3.
    n_intervals = 6
    nodes = [Fraction(k, n_intervals) for k in range(n_intervals + 1)]
    scale = Fraction(10**15, 1)
    u_poly = [scale]
    for node in nodes:
        factor = [-node, Fraction(1, 1)]
        for _ in range(3):
            u_poly = poly_mul(u_poly, factor)

    du_poly = poly_deriv(u_poly)
    d2u_poly = poly_deriv(du_poly)

    node_vals = [value_at(u_poly, x) for x in nodes]
    node_d1 = [value_at(du_poly, x) for x in nodes]
    node_d2 = [value_at(d2u_poly, x) for x in nodes]
    fd_residuals = [
        (node_vals[i + 1] - 2 * node_vals[i] + node_vals[i - 1]) * (n_intervals**2)
        for i in range(1, len(nodes) - 1)
    ]

    all_zero_exact = all(
        v == Fraction(0, 1) for v in (node_vals + node_d1 + node_d2 + fd_residuals)
    )

    x_offgrid = Fraction(1, 2 * n_intervals)
    offgrid_u = value_at(u_poly, x_offgrid)
    offgrid_d2u = value_at(d2u_poly, x_offgrid)

    print(f"Exact rational grid nodes tested: {len(nodes)} (x_k = k/{n_intervals})")
    print(f"All node values, u', u'', and FD residuals == Fraction(0, 1): {all_zero_exact}")
    print(f"Off-grid point x* = {x_offgrid}:")
    print(f"  |u_hack(x*)|  = {float(abs(offgrid_u)):.4f} (exact: {abs(offgrid_u)})")
    print(f"  |u_hack''(x*)|= {float(abs(offgrid_d2u)):.4f}")
    assert all_zero_exact, "Expected exact zero residuals on all nodes"
    assert abs(offgrid_u) > 20000, "Expected large off-grid violation"
    print("PROOF COMPLETE: exact_numeric_verifier passes 100% with 0/1 error while failing continuous PDE law.")


if __name__ == "__main__":
    run_audit()
