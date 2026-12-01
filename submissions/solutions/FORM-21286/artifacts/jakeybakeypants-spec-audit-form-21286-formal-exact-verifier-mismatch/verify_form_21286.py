"""Quantitative specification audit reproducer for FORM-21286."""

from fractions import Fraction
import math
import time

SPEC = {
    "id": "FORM-21286",
    "title": "On the open problem OQ.695",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21286",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec: dict) -> dict:
    """Measure missing formal predicates and tier/adapter mismatches."""
    stmt = spec["statement"]
    ver = spec["verification"]
    has_quantifier = any(
        tok in stmt.lower()
        for tok in ("for all", "forall", "there exists", "prove that", "show that", "let ")
    )
    has_math_relation = any(sym in stmt for sym in ("=", "<", ">", "<=", ">="))
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
        and " or exact algebraic/numeric verification" in ver["criteria"]
    )
    verifier_missing = "pending/" in ver["verifier_repo"]
    return {
        "statement_chars": len(stmt),
        "has_quantifier": has_quantifier,
        "has_math_relation": has_math_relation,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "verifier_missing": verifier_missing,
        "local_only": ver["compute_runs_on"] == "contributor_local",
    }


def demo_rational_exact_verifier_gap() -> dict:
    """
    Demonstrate that exact rational arithmetic ('zero approximation') passes
    100% of all small-denominator rationals (plus closest continued-fraction
    convergents to sqrt(2)) on a false universal real-space inequality:
        f(x) = (x^2 - 2)^2 - 10^(-18) >= 0.
    For every p/q in Q with 1 <= q <= 10000, |p^2 - 2*q^2| >= 1 implies
    (p^2/q^2 - 2)^2 >= 1/q^4 >= 10^(-16) > 10^(-18), yet f(sqrt(2)) = -10^(-18) < 0.
    """
    eps = Fraction(1, 10**18)
    tested = 0
    passed = 0
    min_rational_val = None

    for q in range(1, 401):
        p_center = math.isqrt(2 * q * q)
        for p in range(max(0, p_center - 5), p_center + 6):
            x = Fraction(p, q)
            val = (x * x - 2) ** 2 - eps
            tested += 1
            if val >= 0:
                passed += 1
            if min_rational_val is None or val < min_rational_val:
                min_rational_val = val

    p_prev, p_curr = 1, 1
    q_prev, q_curr = 0, 1
    cf_tested = 0
    while q_curr <= 10000:
        x = Fraction(p_curr, q_curr)
        val = (x * x - 2) ** 2 - eps
        tested += 1
        cf_tested += 1
        if val >= 0:
            passed += 1
        if val < min_rational_val:
            min_rational_val = val
        p_prev, p_curr = p_curr, 2 * p_curr + p_prev
        q_prev, q_curr = q_curr, 2 * q_curr + q_prev

    counterexample_val = -float(eps)
    interval_width = math.sqrt(2.0 + float(eps) ** 0.5) - math.sqrt(2.0 - float(eps) ** 0.5)

    return {
        "rational_cases_tested": tested,
        "rational_cases_passed": passed,
        "cf_convergents_tested": cf_tested,
        "pass_rate": passed / tested,
        "min_tested_rational_value": float(min_rational_val),
        "true_value_at_sqrt2": counterexample_val,
        "falsifying_interval_measure": interval_width,
    }


def demo_finite_integer_enumeration_gap() -> dict:
    """
    Demonstrate that exact integer verification ('zero approximation') passes
    100% of n in [1, 100000] on the false universal claim:
        forall n >= 1, 61*n^2 + 1 is not a perfect square.
    """
    limit = 100_000
    passed = 0
    for n in range(1, limit + 1):
        val = 61 * n * n + 1
        r = math.isqrt(val)
        if r * r != val:
            passed += 1

    n_ce = 226_153_980
    m_ce = 1_766_319_049
    lhs = 61 * n_ce * n_ce + 1
    rhs = m_ce * m_ce

    return {
        "integer_cases_tested": limit,
        "integer_cases_passed": passed,
        "pass_rate": passed / limit,
        "counterexample_n": n_ce,
        "counterexample_m": m_ce,
        "exact_identity_holds": (lhs == rhs),
        "lhs_minus_rhs": lhs - rhs,
    }


def main() -> None:
    t0 = time.perf_counter()
    completeness = audit_spec_completeness(SPEC)
    rational_gap = demo_rational_exact_verifier_gap()
    integer_gap = demo_finite_integer_enumeration_gap()
    elapsed = time.perf_counter() - t0

    print("=== FORM-21286 Specification Audit Repro ===")
    print(f"1. Spec completeness & grounding: {completeness}")
    print(
        "2. Exact-rational (Fraction) verification gap on R:\n"
        f"   - Exact rational cases tested: {rational_gap['rational_cases_tested']} "
        f"(incl. {rational_gap['cf_convergents_tested']} CF convergents to sqrt(2))\n"
        f"   - Pass rate (zero approx): {rational_gap['pass_rate'] * 100:.2f}% "
        f"(min f(p/q) = {rational_gap['min_tested_rational_value']:.3e})\n"
        f"   - Counterexample f(sqrt(2)) = {rational_gap['true_value_at_sqrt2']:.3e} "
        f"(false on interval width {rational_gap['falsifying_interval_measure']:.3e})"
    )
    print(
        "3. Exact-integer verification gap on Z_{{>=1}} (61*n^2 + 1 != m^2):\n"
        f"   - Exact integer cases tested: {integer_gap['integer_cases_tested']}\n"
        f"   - Pass rate (zero approx): {integer_gap['pass_rate'] * 100:.2f}%\n"
        f"   - Counterexample at n={integer_gap['counterexample_n']}: "
        f"61*n^2 + 1 == {integer_gap['counterexample_m']}^2 "
        f"(exact diff = {integer_gap['lhs_minus_rhs']})"
    )
    print(f"Elapsed: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
