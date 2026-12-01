from fractions import Fraction
import math
import time


def f_exact(x: Fraction) -> Fraction:
    return (2 * x * x - 1) ** 2 - Fraction(1, 10**10)


def g_exact(n: int) -> int:
    return (n - 50000) ** 2 - 1


def main() -> None:
    t0 = time.perf_counter()

    # 1. Exact rational grid verification (zero approximation) over all reduced
    # rationals p/q in (0, 1) with denominator q <= 200.
    count_rationals = 0
    min_val = None
    min_point = None
    for q in range(2, 201):
        for p in range(1, q):
            if math.gcd(p, q) == 1:
                x = Fraction(p, q)
                val = f_exact(x)
                count_rationals += 1
                if min_val is None or val < min_val:
                    min_val = val
                    min_point = x

    assert min_val is not None and min_val > 0, "Expected all tested rationals to pass"

    # Yet f(x) < 0 at rational convergent 408/577 and irrational 1/sqrt(2) in (0, 1)
    ce_rational = Fraction(408, 577)
    ce_val = f_exact(ce_rational)
    assert ce_val < 0, "Expected counterexample at 408/577"

    # 2. Exact integer verification over bounded domain n in [1, 20000]
    tested_ints = 20000
    min_int_val = min(g_exact(n) for n in range(1, tested_ints + 1))
    assert min_int_val > 0, "Expected all tested integers to pass"
    ce_int = 50000
    ce_int_val = g_exact(ce_int)
    assert ce_int_val < 0, "Expected counterexample at n=50000"

    # 3. Structural spec audit assertions on FORM-21304 metadata
    spec = {
        "id": "FORM-21304",
        "subfield": "Analysis & PDEs",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21304",
        "compute_runs_on": "contributor_local",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "> Analysis & PDEs. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
    }

    has_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    has_tier_adapter_mismatch = (
        spec["tier"] == "tier1_formal"
        and spec["adapter"] == "exact_numeric_verifier"
    )
    has_missing_math_content = not any(
        tok in spec["statement"] for tok in ("=", "<", ">", "OQ", "560", "Bencze")
    )

    elapsed = time.perf_counter() - t0
    print(f"FORM-21304 Spec Audit Repro (elapsed: {elapsed:.3f}s)")
    print(
        f"[1] Rational-grid exact verifier (q <= 200): "
        f"{count_rationals}/{count_rationals} passed; "
        f"min f(x) = {min_val} (~{float(min_val):.3e}) at {min_point}"
    )
    print(
        f"    Counterexample at x = {ce_rational} in (0, 1): "
        f"f({ce_rational}) = {ce_val} (~{float(ce_val):.3e}) < 0"
    )
    print(
        f"[2] Integer-grid exact verifier (1 <= n <= {tested_ints}): "
        f"{tested_ints}/{tested_ints} passed; min g(n) = {min_int_val}"
    )
    print(
        f"    Counterexample at n = {ce_int}: g({ce_int}) = {ce_int_val} < 0"
    )
    print(
        f"[3] Structural defects: pending_verifier={has_pending_verifier}, "
        f"tier_adapter_mismatch={has_tier_adapter_mismatch}, "
        f"missing_math_statement={has_missing_math_content}"
    )


if __name__ == "__main__":
    main()
