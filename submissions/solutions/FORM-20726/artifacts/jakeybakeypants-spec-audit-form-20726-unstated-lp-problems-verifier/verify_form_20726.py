from fractions import Fraction
import math


def audit_spec_metadata() -> dict:
    spec = {
        "id": "FORM-20726",
        "title": "On two long standing open problems on $L_p$-spaces",
        "statement": (
            "Peer-reviewed open frontier (2020, 1 citations) in Mathematics > "
            "Analysis & PDEs. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20726",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }
    math_tokens = ["L_p", "Banach", "norm", "measure", "subspace", "forall", "exists"]
    statement_lower = spec["statement"].lower()
    math_hits = sum(1 for tok in math_tokens if tok.lower() in statement_lower)
    is_pending = "pending/" in spec["verifier_repo"]
    has_or_bypass = " or exact algebraic/numeric verification" in spec["criteria"]
    return {
        "statement_chars": len(spec["statement"]),
        "math_token_hits": math_hits,
        "pending_verifier": is_pending,
        "criteria_has_numeric_bypass": has_or_bypass,
    }


def rademacher_l1_projection_norm(m: int) -> Fraction:
    """Exact L1 operator norm of the orthogonal projection P_m onto span(r_1 to r_m)
    in L_1({-1, 1}^m, 2^{-m}) evaluated on the Dirac atom f_0 = 2^m * 1_{(1, to, 1)}.
    Since |P_m f_0(x)| = |sum_{j=1}^m x_j| and ||f_0||_1 = 1,
    ||P_m||_{1->1} = E|sum_{j=1}^m x_j| = 2^{-m} * sum_{k=0}^m C(m,k) * |2k - m|.
    """
    total = Fraction(0, 1)
    denom = 1 << m
    for k in range(m + 1):
        coeff = math.comb(m, k)
        total += Fraction(coeff * abs(2 * k - m), denom)
    return total


def demo_finite_vs_infinite_lp() -> None:
    print("[1] Finite-dimensional exact rational projection vs infinite-dim L_1:")
    print("    m | ||P_m||_{2->2} | exact ||P_m||_{1->1} | decimal   | sqrt(2m/pi)")
    for m in (1, 2, 4, 6, 8, 10, 12, 16, 20):
        l2_norm = Fraction(1, 1)
        l1_norm = rademacher_l1_projection_norm(m)
        asymp = math.sqrt(2.0 * m / math.pi)
        print(
            f"   {m:2d} | {str(l2_norm):>14s} | {str(l1_norm):>19s} | "
            f"{float(l1_norm):9.5f} | {asymp:11.5f}"
        )


def demo_p_range_loophole() -> None:
    test_pairs = [
        ([Fraction(1, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(0, 1)]),
        ([Fraction(1, 1), Fraction(0, 1)], [Fraction(1, 1), Fraction(0, 1)]),
        ([Fraction(3, 2), Fraction(-1, 3)], [Fraction(1, 4), Fraction(5, 6)]),
        ([Fraction(2, 5), Fraction(7, 3)], [Fraction(-3, 4), Fraction(1, 2)]),
    ]
    print("\n[2] P-range gaming under unspecified p (exact Fraction residuals):")
    for p in (1, 2, 4):
        max_violation = None
        for f, g in test_pairs:
            lhs = sum((abs(fi + gi) ** p + abs(fi - gi) ** p) for fi, gi in zip(f, g))
            rhs = Fraction(2, 1) * sum((abs(fi) ** p + abs(gi) ** p) for fi, gi in zip(f, g))
            violation = lhs - rhs
            if max_violation is None or violation > max_violation:
                max_violation = violation
        status = "PASS (0 violation)" if max_violation <= 0 else f"FAIL (+{max_violation})"
        print(f"    p={p}: max(LHS - RHS) = {max_violation} -> {status}")


def demo_zero_approx_contradiction() -> None:
    target = 4
    is_perfect_cube = any(k ** 3 == target for k in range(1, 3))
    print("\n[3] Exact-numeric zero-approximation contradiction for f=(1,1), p=3/2:")
    print(f"    ||f||_{{3/2}}^3 = {target}, perfect cube = {is_perfect_cube} -> ||f||_{{3/2}} irrational")


def main() -> None:
    print("=== FORM-20726 Spec Audit Quantitative Repro ===")
    meta = audit_spec_metadata()
    print("[0] Spec Metadata Audit:")
    for k, v in meta.items():
        print(f"    {k}: {v}")
    demo_finite_vs_infinite_lp()
    demo_p_range_loophole()
    demo_zero_approx_contradiction()


if __name__ == "__main__":
    main()
