import json
import math
import time

SPEC = {
    "id": "FORM-21567",
    "title": "Monthly Unsolved Problems, 1969-1997",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "source_type": "openalex_literature",
    "publication_year": 1997,
    "statement": (
        "Peer-reviewed open frontier (1997, 8 citations) in Mathematics > Number Theory. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21567",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    d = 3
    while d <= limit:
        if n % d == 0:
            return False
        d += 2
    return True


def audit_specification(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    checks = {
        "single_problem_pinned": False,
        "mathematical_statement_present": math_token_hits > 0,
        "tier_matches_adapter": ver["tier"] != "tier1_formal" or ver["adapter"] != "exact_numeric_verifier",
        "non_pending_ci_verifier": (
            not ver["verifier_repo"].startswith("verifiers/pending/")
            and ver["compute_runs_on"] != "contributor_local"
        ),
    }
    passed = sum(1 for ok in checks.values() if ok)
    return {
        "checks": checks,
        "passed_count": passed,
        "total_checks": len(checks),
        "disjunctive_numeric_escape_clause": "or exact algebraic/numeric verification" in ver["criteria"],
    }


def test_euler_quartic_bounded(bound: int = 200) -> dict:
    pair_sums = {}
    for a in range(1, bound + 1):
        a4 = a ** 4
        for b in range(a, bound + 1):
            s = a4 + b ** 4
            if s not in pair_sums:
                pair_sums[s] = (a, b)

    bounded_hits = 0
    for d in range(2, bound + 1):
        d4 = d ** 4
        for c in range(1, d):
            rem = d4 - c ** 4
            if rem in pair_sums:
                a, b = pair_sums[rem]
                if b <= c:
                    bounded_hits += 1

    lhs = 95800 ** 4 + 217519 ** 4 + 414560 ** 4
    rhs = 422481 ** 4
    return {
        "claim": "No positive integers satisfy a^4 + b^4 + c^4 = d^4",
        "bounded_domain": f"1 <= a <= b <= c < d <= {bound}",
        "bounded_triples_checked": (bound * (bound - 1) * (bound - 2)) // 6,
        "bounded_counterexamples_found": bounded_hits,
        "bounded_exact_verifier_passes": bounded_hits == 0,
        "actual_counterexample_verified_exact": lhs == rhs,
        "counterexample": "95800^4 + 217519^4 + 414560^4 = 422481^4",
        "exact_value": str(lhs),
    }


def test_fermat_primes_bounded() -> dict:
    bounded_results = [is_prime_exact((1 << (1 << n)) + 1) for n in range(5)]
    f5 = (1 << 32) + 1
    factor_a, factor_b = 641, 6700417
    return {
        "claim": "F_n = 2^(2^n) + 1 is prime for all n >= 0",
        "bounded_domain": "0 <= n <= 4",
        "bounded_passed": sum(1 for x in bounded_results if x),
        "bounded_total": len(bounded_results),
        "bounded_exact_verifier_passes": all(bounded_results),
        "actual_counterexample_verified_exact": (factor_a * factor_b == f5) and not is_prime_exact(f5),
        "counterexample": f"F_5 = {f5} = {factor_a} * {factor_b}",
    }


def test_euler_quadratic_bounded() -> dict:
    bounded_results = [is_prime_exact(n * n + n + 41) for n in range(40)]
    n40 = 40 * 40 + 40 + 41
    return {
        "claim": "n^2 + n + 41 is prime for all n >= 0",
        "bounded_domain": "0 <= n <= 39",
        "bounded_passed": sum(1 for x in bounded_results if x),
        "bounded_total": len(bounded_results),
        "bounded_exact_verifier_passes": all(bounded_results),
        "actual_counterexample_verified_exact": (n40 == 41 * 41) and not is_prime_exact(n40),
        "counterexample": f"n=40 gives {n40} = 41^2",
    }


def main() -> None:
    t0 = time.perf_counter()
    spec_audit = audit_specification(SPEC)
    cases = [
        test_euler_quartic_bounded(200),
        test_fermat_primes_bounded(),
        test_euler_quadratic_bounded(),
    ]
    false_positives = sum(
        1 for c in cases if c["bounded_exact_verifier_passes"] and c["actual_counterexample_verified_exact"]
    )
    elapsed = time.perf_counter() - t0

    report = {
        "problem_id": SPEC["id"],
        "spec_audit": spec_audit,
        "exact_numeric_false_positive_demo": {
            "false_universal_conjectures_tested": len(cases),
            "accepted_by_bounded_exact_numeric_verifier": false_positives,
            "false_positive_rate": round(false_positives / len(cases), 4),
            "cases": cases,
        },
        "runtime_seconds": round(elapsed, 4),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
