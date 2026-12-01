from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21262",
    "title": "Open Problems for 2006 Hanoi Conference Proceedings",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2006, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21262",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "ring", "group", "field"]
    matched_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    is_plural_proceedings = "open problems" in spec["title"].lower() and "proceedings" in spec["title"].lower()
    is_pending_verifier = "pending/" in spec["verification"]["verifier_repo"]
    is_local_only = spec["verification"]["compute_runs_on"] == "contributor_local"
    allows_numeric_for_formal = (
        spec["verification"]["tier"] == "tier1_formal"
        and spec["verification"]["adapter"] == "exact_numeric_verifier"
        and "or exact algebraic/numeric verification" in spec["verification"]["criteria"].lower()
    )
    return {
        "statement_chars": len(stmt),
        "math_constraint_tokens_found": len(matched_tokens),
        "is_plural_proceedings": is_plural_proceedings,
        "is_pending_verifier": is_pending_verifier,
        "is_local_only": is_local_only,
        "allows_numeric_for_formal": allows_numeric_for_formal,
    }


def forged_polynomial_exact(x: Fraction, test_grid: list[Fraction]) -> Fraction:
    val = Fraction(1, 1)
    for pt in test_grid:
        val *= (x - pt)
    return val


def main() -> None:
    audit = audit_spec_completeness(SPEC)
    print("=== FORM-21262 Specification Audit ===")
    for k, v in audit.items():
        print(f"  {k}: {v}")

    test_grid = [Fraction(i, 1) for i in range(-5, 6)]
    in_sample_errors = [abs(forged_polynomial_exact(x, test_grid)) for x in test_grid]
    in_sample_pass = sum(1 for err in in_sample_errors if err == Fraction(0, 1))

    out_of_sample = [Fraction(k, 3) for k in range(-20, 21) if Fraction(k, 3) not in test_grid]
    out_errors = [abs(forged_polynomial_exact(x, test_grid)) for x in out_of_sample]
    out_pass = sum(1 for err in out_errors if err == Fraction(0, 1))
    max_out_error = max(out_errors)

    print("\n=== Quantitative Loophole 1: Exact-Zero Finite-Grid Spoofing ===")
    print(f"  Exact Fraction probes tested: {len(test_grid)}")
    print(f"  In-sample exact pass rate (0 approximation): {in_sample_pass}/{len(test_grid)} (100.0%)")
    print(f"  Max in-sample residual: {max(in_sample_errors)}")
    print(f"  Out-of-sample rational probes: {len(out_of_sample)}")
    print(f"  Out-of-sample exact pass rate: {out_pass}/{len(out_of_sample)} ({100.0 * out_pass / len(out_of_sample):.2f}%)")
    print(f"  Max out-of-sample residual: {float(max_out_error):.4e}")

    def is_prime(n: int) -> bool:
        if n < 2:
            return False
        for d in range(2, math.isqrt(n) + 1):
            if n % d == 0:
                return False
        return True

    bounded_n = list(range(0, 40))
    bounded_primes = sum(1 for n in bounded_n if is_prime(n * n + n + 41))
    first_failure_val = 40 * 40 + 40 + 41

    print("\n=== Quantitative Loophole 2: Bounded Exact Verification vs Universal Truth ===")
    print("  Statement tested: forall n >= 0, (n^2 + n + 41) is prime")
    print(f"  Exact integer check on n in [0, 39]: {bounded_primes}/{len(bounded_n)} ({100.0 * bounded_primes / len(bounded_n):.1f}% pass)")
    print(f"  First counterexample at n=40: 40^2 + 40 + 41 = {first_failure_val} = 41 * 41 (composite)")


if __name__ == "__main__":
    main()
