from fractions import Fraction
import math


SPEC = {
    "id": "FORM-21344",
    "title": "On the open problem OQ. 469",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "publication_year": 2001,
    "cited_by_count": 0,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21344",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def poly_value(x: Fraction, y: Fraction) -> Fraction:
    dx = 338 * x - 239
    dy = 306 * y - 265
    return 1_000_000 * (dx * dx + dy * dy) - 1


def farey_unit_interval(max_denom: int) -> list[Fraction]:
    pts = {Fraction(0, 1), Fraction(1, 1)}
    for q in range(1, max_denom + 1):
        for p in range(1, q):
            if math.gcd(p, q) == 1:
                pts.add(Fraction(p, q))
    return sorted(pts)


def main() -> None:
    v = SPEC["verification"]
    stmt = SPEC["statement"]

    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    is_pending = v["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = " or " in v["criteria"].lower()
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )

    print("=== FORM-21344 Spec Audit Quantitative Repro ===")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Mathematical predicate tokens in statement: {math_token_hits}")
    print(f"Tier / Adapter: {v['tier']} / {v['adapter']} (mismatch={tier_adapter_mismatch})")
    print(f"Verifier repo pending: {is_pending} ({v['verifier_repo']})")
    print(f"Criteria contains formal-or-numeric bypass: {has_or_bypass}")
    print(f"Compute location: {v['compute_runs_on']}")

    grid = farey_unit_interval(20)
    total = 0
    passed = 0
    min_val = None
    for x in grid:
        for y in grid:
            val = poly_value(x, y)
            total += 1
            if val >= 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val

    counterexample = (Fraction(239, 338), Fraction(265, 306))
    ce_val = poly_value(*counterexample)
    pass_rate = 100.0 * passed / total

    print("\n--- Repro 1: Exact-Numeric vs Tier-1 Universal Quantification Gap ---")
    print(f"Exact rational grid size (F_20 x F_20): {total} points")
    print(f"Exact numeric pass count (P(x, y) >= 0): {passed}/{total} ({pass_rate:.4f}%)")
    print(f"Minimum observed exact value on F_20 x F_20: {min_val} (~{float(min_val):.4f})")
    print(f"Counterexample (exact Fraction): x={counterexample[0]}, y={counterexample[1]}")
    print(f"Counterexample value P(x*, y*): {ce_val} (< 0 => universal claim FALSE)")

    platonic_solids = [
        ("tetrahedron", 4, 6, 4),
        ("cube", 8, 12, 6),
        ("octahedron", 6, 12, 8),
        ("dodecahedron", 20, 30, 12),
        ("icosahedron", 12, 30, 20),
    ]
    euler_residuals = [v_cnt - e_cnt + f_cnt - 2 for _, v_cnt, e_cnt, f_cnt in platonic_solids]
    max_abs_err = max(abs(r) for r in euler_residuals)

    print("\n--- Repro 2: Undefined Target Tautology Under Pending Verifier ---")
    print(f"Self-selected exact check (Platonic Euler chi - 2): {euler_residuals}")
    print(f"Max exact error across 5 polyhedra: {max_abs_err} (0 approximation)")

    assert math_token_hits == 0
    assert tier_adapter_mismatch and is_pending and has_or_bypass
    assert passed == total and min_val is not None and min_val > 0
    assert ce_val < 0
    assert max_abs_err == 0
    print("\nVERIFIED: FORM-21344 spec admits 100% exact-numeric gaming without formal proof.")


if __name__ == "__main__":
    main()
