import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21313",
    "title": "On the open problem OQ. 580",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21313",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def audit_spec_structure():
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture"]
    has_math_predicate = any(tok in stmt.lower() for tok in math_tokens if tok != ">")
    v = SPEC["verification"]
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    has_disjunctive_escape = " or " in v["criteria"].lower()
    verifier_pending = "pending" in v["verifier_repo"]
    print("=== 1. SPEC STRUCTURAL AUDIT ===")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Contains explicit mathematical predicate: {has_math_predicate}")
    print(f"Verifier repo pending: {verifier_pending} ({v['verifier_repo']})")
    print(f"Tier/adapter mismatch (tier1_formal vs exact_numeric_verifier): {tier_adapter_mismatch}")
    print(f"Disjunctive criteria (Formal proof OR numeric check): {has_disjunctive_escape}")


def find_pell_counterexample(d_val):
    a0 = math.isqrt(d_val)
    m, d, a = 0, 1, a0
    num_prev, num = 1, a0
    den_prev, den = 0, 1
    while num * num - d_val * den * den != 1:
        m = d * a - m
        d = (d_val - m * m) // d
        a = (a0 + m) // d
        num_prev, num = num, a * num + num_prev
        den_prev, den = den, a * den + den_prev
    return num, den


def demo_finite_numeric_false_positive():
    d_val = 991
    n_limit = 250_000
    passed = 0
    for n in range(1, n_limit + 1):
        val = d_val * n * n + 1
        root = math.isqrt(val)
        if root * root != val:
            passed += 1
    x_ce, n_ce = find_pell_counterexample(d_val)
    is_counterexample = (x_ce * x_ce == d_val * n_ce * n_ce + 1)
    print("\n=== 2. FINITE EXACT-NUMERIC FALSE POSITIVE (TIER1 BYPASS) ===")
    print(f"False universal claim: 991*n^2 + 1 is never a square for n >= 1")
    print(f"Exact integer checks passed (1 to {n_limit}): {passed}/{n_limit} ({100.0 * passed / n_limit:.1f}%)")
    print(f"Smallest exact counterexample n_ce ({len(str(n_ce))} digits): {n_ce}")
    print(f"Counterexample verified exactly (x^2 == 991*n^2 + 1): {is_counterexample}")


def demo_geometry_float_vs_exact():
    trials = 1000
    false_collinear_count = 0
    for k in range(trials):
        bx, by = 10**8 + k, 10**8 + k + 1
        cx, cy = 2 * 10**8 + 2 * k + 1, 2 * 10**8 + 2 * k + 3
        exact_det = bx * cy - by * cx
        float_det = float(bx) * float(cy) - float(by) * float(cx)
        if exact_det != 0 and float_det == 0.0:
            false_collinear_count += 1

    exact_id = Fraction(1, 10) + Fraction(2, 10) - Fraction(3, 10)
    float_id = 0.1 + 0.2 - 0.3
    print("\n=== 3. GEOMETRY EXACT VS FLOAT64 ZERO-APPROXIMATION FAILURE ===")
    print(f"Non-degenerate triangles tested (exact det == -1): {trials}")
    print(
        f"Triangles falsely flagged degenerate (float64 det == 0.0): "
        f"{false_collinear_count}/{trials} ({100.0 * false_collinear_count / trials:.1f}%)"
    )
    print(f"Exact rational identity (1/10 + 2/10 - 3/10): {exact_id}")
    print(f"IEEE-754 float64 residual (0.1 + 0.2 - 0.3): {float_id:.3e} (fails zero-approx check)")


if __name__ == "__main__":
    audit_spec_structure()
    demo_finite_numeric_false_positive()
    demo_geometry_float_vs_exact()
