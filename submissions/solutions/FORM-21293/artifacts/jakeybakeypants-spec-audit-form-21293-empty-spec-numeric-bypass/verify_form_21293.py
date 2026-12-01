import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21293",
    "title": "On the open problem OQ.805",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21293",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_specification() -> None:
    stmt = SPEC["statement"]
    ver = SPEC["verification"]
    math_tokens = ["forall", "exists", "=", "<=", ">=", "triangle", "manifold"]
    found_tokens = [tok for tok in math_tokens if tok in stmt.lower()]

    print("=== FORM-21293 Specification Audit ===")
    print(f"Title: {SPEC['title']!r}")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Mathematical predicates/quantifiers in statement: {found_tokens}")
    print(f"Tier / Adapter: {ver['tier']} / {ver['adapter']}")
    print(f"Verifier repo: {ver['verifier_repo']}")
    print(f"Compute location: {ver['compute_runs_on']}")
    print(f"Disjunctive 'or' in criteria: {' or ' in ver['criteria'].lower()}")


def demonstrate_exact_numeric_bypass() -> None:
    # Universal geometric claim over non-degenerate triangles (a, b, c) in R_{>0}^3:
    # F(a, b, c) = (b^2 - 2*a^2)^2 - 1e-10 * (a^2 + b^2 + c^2)^2 >= 0
    # Demonstrates why 'exact numeric verification with zero approximation'
    # (via exact_numeric_verifier) is NOT equivalent to a tier1_formal proof.
    eps_inv = 10**10
    eps = Fraction(1, eps_inv)

    int_total = 0
    int_passed = 0
    for a in range(1, 41):
        for b in range(a, 41):
            for c in range(b, min(a + b, 41)):
                int_total += 1
                lhs = (b * b - 2 * a * a) ** 2 * eps_inv
                rhs = (a * a + b * b + c * c) ** 2
                if lhs >= rhs:
                    int_passed += 1

    bs = sorted({Fraction(p, q) for q in range(1, 26) for p in range(1, 2 * q + 1)})
    cs = sorted({Fraction(r, s) for s in range(1, 9) for r in range(1, 3 * s)})

    rat_total = 0
    rat_passed = 0
    for b in bs:
        b2 = b * b
        b_term = (b2 - 2) * (b2 - 2)
        low = abs(b - 1)
        high = b + 1
        for c in cs:
            if low < c < high:
                rat_total += 1
                s2 = 1 + b2 + c * c
                if b_term - eps * s2 * s2 >= 0:
                    rat_passed += 1

    # Exact rational counterexample (using Pell convergent 577/408 to sqrt(2))
    a_ce = Fraction(1)
    b_ce = Fraction(577, 408)
    c_ce = Fraction(7, 4)
    assert a_ce + b_ce > c_ce and b_ce + c_ce > a_ce and c_ce + a_ce > b_ce
    val_ce = (b_ce * b_ce - 2 * a_ce * a_ce) ** 2 - eps * (
        a_ce * a_ce + b_ce * b_ce + c_ce * c_ce
    ) ** 2
    assert val_ce < 0

    # Exact analytic value at real right triangle (1, sqrt(2), sqrt(3)):
    # b^2 - 2*a^2 = 0 exactly, (a^2 + b^2 + c^2)^2 = 36
    real_val = -36.0 * (10.0 ** -10)
    assert 1.0 + math.sqrt(2.0) > math.sqrt(3.0)
    assert real_val < 0.0

    print("\n=== Exact-Numeric vs Formal-Proof Soundness Gap ===")
    print(
        f"Integer triangles (1 <= a <= b <= c <= 40): "
        f"{int_passed}/{int_total} passed ({100.0 * int_passed / int_total:.2f}%)"
    )
    print(
        f"Rational triangles (a=1, q<=25, s<=8): "
        f"{rat_passed}/{rat_total} passed ({100.0 * rat_passed / rat_total:.2f}%)"
    )
    print(
        f"Exact rational counterexample (1, 577/408, 7/4): "
        f"F = {val_ce} (~{float(val_ce):.4e} < 0)"
    )
    print(
        f"Real right triangle (1, sqrt(2), sqrt(3)): "
        f"F = {real_val:.4e} < 0 (irrational point unrepresentable as Fraction)"
    )


if __name__ == "__main__":
    audit_specification()
    demonstrate_exact_numeric_bypass()
