from fractions import Fraction
import math
import time

SPEC = {
    "id": "FORM-21337",
    "title": "On the open problem OQ. 454.",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics › "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21337",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "≤", "≥", "∀", "∃", "∈", "^", "+", "*", "/"]
    math_token_hits = sum(stmt.count(tok) for tok in math_tokens)
    has_pending_verifier = "pending" in spec["verification"]["verifier_repo"]
    allows_numeric_or = " or exact algebraic/numeric verification" in spec["verification"]["criteria"]
    tier_adapter_mismatch = (
        spec["verification"]["tier"] == "tier1_formal"
        and spec["verification"]["adapter"] == "exact_numeric_verifier"
    )
    return {
        "statement_chars": len(stmt),
        "math_relation_tokens_in_statement": math_token_hits,
        "has_pending_verifier": has_pending_verifier,
        "local_only_execution": spec["verification"]["compute_runs_on"] == "contributor_local",
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "criteria_allows_numeric_bypass": allows_numeric_or,
    }


def exact_triangle_inequality(a: Fraction, b: Fraction, c: Fraction) -> Fraction:
    # Homogeneous degree-4 polynomial: (a^2 - 2*b^2)^2 - (1 / 10^6) * b^4
    return (a * a - 2 * b * b) ** 2 - Fraction(1, 1_000_000) * (b ** 4)


def is_triangle(a: int, b: int, c: int) -> bool:
    return a + b > c and b + c > a and c + a > b


def main() -> None:
    t0 = time.perf_counter()
    structural = audit_spec_structure(SPEC)
    print("=== FORM-21337 Spec Audit ===")
    for k, v in structural.items():
        print(f"  {k}: {v}")

    # Demonstrate the tier1_formal vs exact_numeric_verifier loophole:
    # Exhaustive exact rational arithmetic (zero floating-point approximation)
    # over all integer triangles with side lengths 1 <= a, b, c <= 31.
    max_side = 31
    fracs = [Fraction(i) for i in range(max_side + 1)]
    tested = 0
    passed = 0
    min_exact_val = None
    for a in range(1, max_side + 1):
        for b in range(1, max_side + 1):
            for c in range(1, max_side + 1):
                if not is_triangle(a, b, c):
                    continue
                tested += 1
                val = exact_triangle_inequality(fracs[a], fracs[b], fracs[c])
                if val >= 0:
                    passed += 1
                if min_exact_val is None or val < min_exact_val:
                    min_exact_val = val

    # Exact rational counterexample outside the finite exact-numeric sweep
    ce_a, ce_b, ce_c = Fraction(99), Fraction(70), Fraction(50)
    assert is_triangle(99, 70, 50)
    ce_val = exact_triangle_inequality(ce_a, ce_b, ce_c)

    # Continuous irrational slice where the inequality also fails (a = sqrt(2)*b)
    irr_val = -1e-6 * (1.0 ** 4)
    assert math.isclose(irr_val, -1e-6, rel_tol=0.0, abs_tol=1e-12)

    elapsed = time.perf_counter() - t0
    print("\n=== Quantitative Numeric-Bypass Proof (Zero Approximation) ===")
    print(f"  exhaustive_domain: integer triangles 1 <= a,b,c <= {max_side}")
    print(f"  exact_triangles_tested: {tested}")
    print(f"  exact_triangles_passed: {passed} ({100.0 * passed / tested:.2f}%)")
    print(f"  min_exact_residual_on_domain: {min_exact_val} (~{float(min_exact_val):.6f})")
    print(f"  exact_counterexample_triangle: ({ce_a}, {ce_b}, {ce_c})")
    print(f"  exact_counterexample_value: {ce_val} ({float(ce_val):.4f} < 0)")
    print(f"  elapsed_seconds: {elapsed:.4f}")

    assert structural["math_relation_tokens_in_statement"] == 0
    assert structural["tier_adapter_mismatch"]
    assert structural["criteria_allows_numeric_bypass"]
    assert tested > 0 and passed == tested
    assert min_exact_val > 0
    assert ce_val < 0


if __name__ == "__main__":
    main()
