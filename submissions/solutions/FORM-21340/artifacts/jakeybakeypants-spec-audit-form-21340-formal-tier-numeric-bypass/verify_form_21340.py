import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21340",
    "title": "On the open problem OQ.510",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics › "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21340",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]
    math_tokens = ["=", "<", ">", "forall", "exists", "OQ.510", "theorem", "lemma"]
    found_tokens = [tok for tok in math_tokens if tok in stmt]
    return {
        "statement_chars": len(stmt),
        "math_tokens_in_statement": found_tokens,
        "tier": ver["tier"],
        "adapter": ver["adapter"],
        "verifier_pending": "pending" in ver["verifier_repo"],
        "has_formal_or_numeric_disjunction": " or " in ver["criteria"],
        "local_compute": ver["compute_runs_on"] == "contributor_local",
    }


def eval_poly_exact(x: Fraction) -> Fraction:
    """Exact rational evaluation of P(x) = 10^8 * (2x^2 - 1)^2 - 1."""
    return 10**8 * (2 * x * x - 1) ** 2 - 1


def prove_finite_exact_vs_universal_gap() -> dict:
    # 1. All Farey fractions p/q in [0, 1] with q <= 100 (exact Fraction, 0 rounding)
    farey_count = 0
    farey_pass = 0
    for q in range(1, 101):
        for p in range(0, q + 1):
            if math.gcd(p, q) == 1:
                farey_count += 1
                if eval_poly_exact(Fraction(p, q)) >= 0:
                    farey_pass += 1

    # 2. Dense decimal grid k/1000 for k = 0..1000 (exact Fraction)
    grid_count = 1001
    grid_pass = sum(
        1 for k in range(grid_count) if eval_poly_exact(Fraction(k, 1000)) >= 0
    )

    # 3. All integer non-degenerate triangles (a <= b <= c <= 100, a + b > c)
    tri_count = 0
    tri_pass = 0
    for c in range(1, 101):
        c4 = c**4
        for b in range(1, c + 1):
            a_min = c - b + 1
            for a in range(a_min, b + 1):
                tri_count += 1
                # Exact equivalence to eval_poly_exact(Fraction(a, c)) >= 0
                if 10**8 * (2 * a * a - c * c) ** 2 - c4 >= 0:
                    tri_pass += 1

    # 4. Exact counterexample triangle (a, b, c) = (408, 408, 577)
    a_ce, b_ce, c_ce = 408, 408, 577
    is_valid_triangle = (a_ce + b_ce > c_ce) and (a_ce + c_ce > b_ce) and (b_ce + c_ce > a_ce)
    x_ce = Fraction(a_ce, c_ce)
    val_ce = eval_poly_exact(x_ce)

    return {
        "farey_tested": farey_count,
        "farey_passed": farey_pass,
        "grid_tested": grid_count,
        "grid_passed": grid_pass,
        "triangles_tested": tri_count,
        "triangles_passed": tri_pass,
        "counterexample_triangle": (a_ce, b_ce, c_ce),
        "counterexample_valid_triangle": is_valid_triangle,
        "counterexample_ratio": str(x_ce),
        "counterexample_exact_value": str(val_ce),
        "counterexample_float_value": float(val_ce),
    }


def main() -> None:
    audit = audit_spec_structure(SPEC)
    gap = prove_finite_exact_vs_universal_gap()

    assert audit["math_tokens_in_statement"] == []
    assert audit["verifier_pending"] is True
    assert audit["has_formal_or_numeric_disjunction"] is True
    assert gap["farey_passed"] == gap["farey_tested"]
    assert gap["grid_passed"] == gap["grid_tested"]
    assert gap["triangles_passed"] == gap["triangles_tested"]
    assert gap["counterexample_valid_triangle"] is True
    assert Fraction(gap["counterexample_exact_value"]) < 0

    print("=== FORM-21340 Spec Audit Proof ===")
    print(f"Statement length: {audit['statement_chars']} chars")
    print(f"Mathematical predicates/OQ.510 refs in statement: {len(audit['math_tokens_in_statement'])}")
    print(f"Tier/Adapter mismatch: tier={audit['tier']}, adapter={audit['adapter']}")
    print(f"Verifier pending: {audit['verifier_pending']} ({SPEC['verification']['verifier_repo']})")
    print(f"Disjunctive formal-or-numeric criteria: {audit['has_formal_or_numeric_disjunction']}")
    print()
    print("=== Exact-Numeric vs Tier-1 Formal Soundness Gap ===")
    print(
        f"Farey F_100 exact checks: {gap['farey_passed']}/{gap['farey_tested']} passed "
        f"({100.0 * gap['farey_passed'] / gap['farey_tested']:.1f}%)"
    )
    print(
        f"Decimal grid (0.001) exact checks: {gap['grid_passed']}/{gap['grid_tested']} passed "
        f"({100.0 * gap['grid_passed'] / gap['grid_tested']:.1f}%)"
    )
    print(
        f"Integer triangles (c<=100) exact checks: {gap['triangles_passed']}/{gap['triangles_tested']} passed "
        f"({100.0 * gap['triangles_passed'] / gap['triangles_tested']:.1f}%)"
    )
    print(
        f"Counterexample triangle {gap['counterexample_triangle']}: "
        f"P({gap['counterexample_ratio']}) = {gap['counterexample_exact_value']} "
        f"(~{gap['counterexample_float_value']:.6f} < 0)"
    )
    print("Conclusion: exact_numeric_verifier passes 100% on a false universal claim.")


if __name__ == "__main__":
    main()
