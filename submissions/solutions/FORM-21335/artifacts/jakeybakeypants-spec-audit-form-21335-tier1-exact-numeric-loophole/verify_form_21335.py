from fractions import Fraction

SPEC = {
    "id": "FORM-21335",
    "title": "On the open problems OQ. 534 and OQ. 521",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21335",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def triangle_functional(a: Fraction, b: Fraction, c: Fraction) -> Fraction:
    """Exact rational test form in triangle side lengths."""
    x = (b + c - a) / 2
    y = (c + a - b) / 2
    z = (a + b - c) / 2
    return (x - 7 * y) ** 2 + (y - 7 * z) ** 2 - Fraction(1, 100) * (x**2 + y**2 + z**2)


def is_valid_triangle(a: Fraction, b: Fraction, c: Fraction) -> bool:
    return a > 0 and b > 0 and c > 0 and (a + b > c) and (b + c > a) and (c + a > b)


def main() -> None:
    v = SPEC["verification"]
    has_disjunctive_escape = " or " in v["criteria"].lower()
    is_pending_verifier = "pending" in v["verifier_repo"]
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    compound_title_problems = ["OQ. 534", "OQ. 521"]
    stated_problems_in_statement = sum(
        1 for p in compound_title_problems if p in SPEC["statement"]
    )

    print("=== FORM-21335 Specification Audit ===")
    print(f"Tier vs Adapter mismatch: {tier_adapter_mismatch} ({v['tier']} vs {v['adapter']})")
    print(f"Disjunctive criteria bypass ('or exact numeric'): {has_disjunctive_escape}")
    print(f"Pending/missing verifier repo: {is_pending_verifier} ({v['verifier_repo']})")
    print(f"Compute runs on: {v['compute_runs_on']}")
    print(
        f"Title references {len(compound_title_problems)} problems; "
        f"statement mentions {stated_problems_in_statement}"
    )

    tested = 0
    passed = 0
    min_val = None
    for x_int in range(1, 7):
        for y_int in range(1, 7):
            for z_int in range(1, 7):
                x = Fraction(x_int)
                y = Fraction(y_int)
                z = Fraction(z_int)
                a, b, c = y + z, z + x, x + y
                assert is_valid_triangle(a, b, c)
                val = triangle_functional(a, b, c)
                tested += 1
                if val >= 0:
                    passed += 1
                if min_val is None or val < min_val:
                    min_val = val

    ce_a, ce_b, ce_c = Fraction(8), Fraction(50), Fraction(56)
    assert is_valid_triangle(ce_a, ce_b, ce_c)
    ce_val = triangle_functional(ce_a, ce_b, ce_c)
    assert ce_val < 0

    print("\n=== Quantitative Exploit: Exact Numeric Check vs Universal Proof ===")
    print(f"Bounded exact rational checks passed: {passed}/{tested} ({100.0 * passed / tested:.1f}%)")
    print(f"Minimum exact value on {tested} triangles: {min_val} ({float(min_val):.4f}) >= 0")
    print("Approximation error on all checked points: 0 (exact Fraction arithmetic)")
    print(
        f"Universal counterexample triangle (a,b,c)=({ce_a},{ce_b},{ce_c}): "
        f"val = {ce_val} ({float(ce_val):.4f}) < 0"
    )
    print(
        "Conclusion: criteria allows exact finite Fraction checks (0 error) to pass "
        "in place of a tier1_formal proof, even for false universal claims."
    )


if __name__ == "__main__":
    main()
