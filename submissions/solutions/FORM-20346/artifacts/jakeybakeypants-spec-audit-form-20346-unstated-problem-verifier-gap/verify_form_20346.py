from fractions import Fraction
import time

SPEC = {
    "id": "FORM-20346",
    "title": "On an open problem of F. Qi.",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Analysis & PDEs",
    "statement": (
        "Peer-reviewed open frontier (2002, 9 citations) in Mathematics "
        "\u203a Analysis & PDEs. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20346",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def audit_spec_completeness() -> None:
    stmt = SPEC["statement"]
    ver = SPEC["verification"]
    math_symbols = ("=", "<", ">", "\\forall", "\\exists", "integral", "sum", "lim")
    symbol_hits = [s for s in math_symbols if s in stmt]

    print("[1] Specification Completeness & Identifiability Audit")
    print(f"    title         : {SPEC['title']!r}")
    print(f"    statement len : {len(stmt)} chars")
    print(f"    math symbols  : {len(symbol_hits)} found in statement")
    print(f"    verifier_repo : {ver['verifier_repo']!r} (unimplemented placeholder)")

    assert len(symbol_hits) == 0, "Expected zero mathematical predicates in statement"
    assert "pending/" in ver["verifier_repo"], "Expected pending verifier repo"
    assert "Ready for anti-loophole formalization" in stmt


def audit_criteria_or_bypass() -> None:
    # Without a formalized target proposition, the criteria disjunction
    # (formal proof OR exact numeric verification) accepts arbitrary exact identities.
    lhs = Fraction(1, 2) + Fraction(1, 3)
    rhs = Fraction(5, 6)
    residual = abs(lhs - rhs)
    print("\n[2] Unconstrained Target & Criteria Disjunction Bypass")
    print(f"    trivial exact check: {lhs} == {rhs}, residual = {residual}")
    assert residual == 0


def audit_universal_vs_exact_numeric_gap() -> None:
    # Demonstrates why exact_numeric_verifier cannot validate a tier1_formal
    # universally quantified continuous inequality in Analysis & PDEs.
    # Symmetric scale-invariant rational function on a, b > 0:
    #   H(a, b) = (a/b + b/a - 3650/1537)^2 - 1 / 10^14
    target_sum = Fraction(3650, 1537)
    eps = Fraction(1, 10**14)

    def h_exact(a: int, b: int) -> Fraction:
        ratio_sum = Fraction(a, b) + Fraction(b, a)
        diff = ratio_sum - target_sum
        return diff * diff - eps

    grid_max = 50
    total_checked = 0
    passed = 0
    for a in range(1, grid_max + 1):
        for b in range(1, grid_max + 1):
            total_checked += 1
            if h_exact(a, b) >= 0:
                passed += 1

    counterexample = h_exact(53, 29)
    print("\n[3] Tier-1 Formal vs. Exact Numeric Verifier Loophole")
    print(f"    exact grid tested : (a, b) in [1, {grid_max}]^2 ({total_checked} pairs)")
    print(f"    exact pass count  : {passed}/{total_checked} ({100.0 * passed / total_checked:.2f}%)")
    print(f"    counterexample    : H(53, 29) = {counterexample} ({float(counterexample):.3e} < 0)")

    assert passed == total_checked == grid_max * grid_max
    assert counterexample < 0


def main() -> None:
    t0 = time.perf_counter()
    audit_spec_completeness()
    audit_criteria_or_bypass()
    audit_universal_vs_exact_numeric_gap()
    dt = time.perf_counter() - t0
    print(f"\nAUDIT PASSED: 3 concrete specification loopholes proven in {dt:.3f}s.")


if __name__ == "__main__":
    main()
