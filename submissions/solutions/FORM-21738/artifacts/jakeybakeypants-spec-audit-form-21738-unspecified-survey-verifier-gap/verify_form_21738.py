import math
import time
from fractions import Fraction

SPEC = {
    "id": "FORM-21738",
    "title": "Some unsolved problems in number theory: Progress made in recent times",
    "publication_year": 1997,
    "statement": "Peer-reviewed open frontier (1997, 0 citations) in Mathematics \u203a Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21738",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "agent_prompt_hint": "Read source paper (https://doi.org/10.1007/bf02838020) for FORM-21738 (Number Theory), extract a loophole-free verifiable problem statement (exact_numeric_verifier), run attempts locally, and open a PR."
}

def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True

def audit_statement_and_tier() -> dict:
    stmt = SPEC["statement"].lower()
    math_tokens = [
        "forall", "exists", "conjecture", "theorem", "prime",
        "integer", "zeta", "polynomial", "=", "<", ">"
    ]
    found_tokens = [tok for tok in math_tokens if tok in stmt]
    verifier_pending = SPEC["verifier_repo"].startswith("verifiers/pending/")
    disjunctive_or = " or " in SPEC["criteria"].lower()
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )
    return {
        "found_math_tokens_in_statement": found_tokens,
        "verifier_pending": verifier_pending,
        "disjunctive_or_in_criteria": disjunctive_or,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "plural_survey_title": "problems" in SPEC["title"].lower(),
    }

def demo_euler_polynomial_loophole() -> dict:
    passed = 0
    total_bounded = 40
    for n in range(total_bounded):
        if is_prime_exact(n * n + n + 41):
            passed += 1
    counterexample_n = 40
    counterexample_val = counterexample_n * counterexample_n + counterexample_n + 41
    return {
        "bounded_range": "0 <= n <= 39",
        "exact_pass_count": passed,
        "exact_total": total_bounded,
        "counterexample_n": counterexample_n,
        "counterexample_val": counterexample_val,
        "is_composite": not is_prime_exact(counterexample_val),
    }

def demo_polya_conjecture_loophole(limit: int = 10000) -> dict:
    omega_total = [0] * (limit + 1)
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for p in range(2, limit + 1):
        if is_prime[p]:
            for mult in range(p * p, limit + 1, p):
                is_prime[mult] = False
            pk = p
            while pk <= limit:
                for mult in range(pk, limit + 1, pk):
                    omega_total[mult] += 1
                pk *= p

    running_sum = 1  # lambda(1) = 1
    checked = 0
    passed = 0
    for n in range(2, limit + 1):
        lam = -1 if (omega_total[n] % 2 == 1) else 1
        running_sum += lam
        checked += 1
        if running_sum <= 0:
            passed += 1
    return {
        "bounded_range": f"2 <= n <= {limit}",
        "exact_pass_count": passed,
        "exact_total": checked,
        "final_L_n": running_sum,
        "known_counterexample": 906150257,
    }

def demo_goldbach_bounded(limit: int = 4000) -> dict:
    primes = [i for i in range(2, limit + 1) if is_prime_exact(i)]
    prime_set = set(primes)
    checked = 0
    passed = 0
    for even_n in range(4, limit + 1, 2):
        checked += 1
        for p in primes:
            if p > even_n // 2:
                break
            if (even_n - p) in prime_set:
                passed += 1
                break
    return {
        "bounded_range": f"4 <= 2m <= {limit}",
        "exact_pass_count": passed,
        "exact_total": checked,
    }

def demo_analytic_exactness_gap() -> dict:
    # Partial sum of sum_{k=1}^M 1/k^2 as exact Fraction vs transcendental pi^2/6
    M = 100
    exact_partial = sum(Fraction(1, k * k) for k in range(1, M + 1))
    target_float = (math.pi ** 2) / 6.0
    abs_err = abs(float(exact_partial) - target_float)
    return {
        "partial_terms": M,
        "exact_rational_digits": len(str(exact_partial.denominator)),
        "residual_error_vs_zeta2": round(abs_err, 6),
    }

def main() -> None:
    t0 = time.perf_counter()
    spec_audit = audit_statement_and_tier()
    euler_res = demo_euler_polynomial_loophole()
    polya_res = demo_polya_conjecture_loophole(10000)
    goldbach_res = demo_goldbach_bounded(4000)
    analytic_res = demo_analytic_exactness_gap()
    elapsed = time.perf_counter() - t0

    print("=== FORM-21738 Spec Audit Quantitative Verification ===")
    print(f"1. Statement math tokens count: {len(spec_audit['found_math_tokens_in_statement'])} (boilerplate only)")
    print(f"2. Plural survey title: {spec_audit['plural_survey_title']} | Verifier pending: {spec_audit['verifier_pending']}")
    print(f"3. Tier/adapter mismatch (tier1_formal vs exact_numeric_verifier): {spec_audit['tier_adapter_mismatch']}")
    print(f"4. Disjunctive 'or' in verification.criteria: {spec_audit['disjunctive_or_in_criteria']}")
    print(
        f"5. False Pi_1 claim (n^2+n+41 prime): exact integer verifier passes "
        f"{euler_res['exact_pass_count']}/{euler_res['exact_total']} ({euler_res['bounded_range']}), "
        f"fails at n={euler_res['counterexample_n']} ({euler_res['counterexample_val']}=41^2)"
    )
    print(
        f"6. False Pi_1 conjecture (Polya L(n)<=0): exact integer verifier passes "
        f"{polya_res['exact_pass_count']}/{polya_res['exact_total']} ({polya_res['bounded_range']}), "
        f"yet true counterexample is at n={polya_res['known_counterexample']}"
    )
    print(
        f"7. Open Pi_1 conjecture (Goldbach): exact integer verifier passes "
        f"{goldbach_res['exact_pass_count']}/{goldbach_res['exact_total']} ({goldbach_res['bounded_range']}) "
        f"without proving universal truth"
    )
    print(
        f"8. Exact rational gap on zeta(2)=pi^2/6: M={analytic_res['partial_terms']} exact Fraction "
        f"(denom digits={analytic_res['exact_rational_digits']}) still has residual {analytic_res['residual_error_vs_zeta2']}"
    )
    print(f"Runtime: {elapsed:.4f}s (pure Python stdlib, zero approximation)")

    assert len(spec_audit["found_math_tokens_in_statement"]) == 0
    assert spec_audit["verifier_pending"] is True
    assert spec_audit["tier_adapter_mismatch"] is True
    assert spec_audit["disjunctive_or_in_criteria"] is True
    assert euler_res["exact_pass_count"] == 40 and euler_res["is_composite"] is True
    assert polya_res["exact_pass_count"] == 9999
    assert goldbach_res["exact_pass_count"] == 1999

if __name__ == "__main__":
    main()
