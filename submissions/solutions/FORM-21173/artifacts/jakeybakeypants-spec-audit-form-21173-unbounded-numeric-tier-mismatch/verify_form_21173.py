import math


SPEC = {
    "id": "FORM-21173",
    "title": "On an ERD\u00d6S\u2019S Open Problem",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "spec_audit": "community_audit_needed",
    "statement": (
        "Peer-reviewed open frontier (2014, 0 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21173",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def sieve_primes(limit: int) -> list[bool]:
    is_prime = [True] * (limit + 1)
    if limit >= 0:
        is_prime[0] = False
    if limit >= 1:
        is_prime[1] = False
    for p in range(2, math.isqrt(limit) + 1):
        if is_prime[p]:
            for m in range(p * p, limit + 1, p):
                is_prime[m] = False
    return is_prime


def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    limit = math.isqrt(n)
    while d <= limit:
        if n % d == 0:
            return False
        d += 2
    return True


def audit_spec_fields(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "prove", "conjecture", "prime", "integer"]
    matched_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    verif = spec["verification"]
    criteria_lower = verif["criteria"].lower()
    disjunctive_bypass = " or exact algebraic/numeric verification" in criteria_lower
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal" and verif["adapter"] == "exact_numeric_verifier"
    )
    pending_verifier = verif["verifier_repo"].startswith("verifiers/pending/")
    local_only = verif["compute_runs_on"] == "contributor_local"
    return {
        "statement_length": len(stmt),
        "math_tokens_in_statement": len(matched_tokens),
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "disjunctive_bypass": disjunctive_bypass,
        "pending_verifier": pending_verifier,
        "local_only": local_only,
    }


def check_polignac_erdos(max_odd: int, is_prime: list[bool]) -> tuple[int, int, int | None]:
    passed = 0
    tested = 0
    first_fail = None
    for n in range(3, max_odd + 1, 2):
        tested += 1
        found = False
        k = 0
        while (1 << k) < n:
            if is_prime[n - (1 << k)]:
                found = True
                break
            k += 1
        if found:
            passed += 1
        elif first_fail is None:
            first_fail = n
    return tested, passed, first_fail


def check_goldbach_other(max_odd: int, is_prime: list[bool]) -> tuple[int, int, int | None]:
    passed = 0
    tested = 0
    first_fail = None
    for n in range(9, max_odd + 1, 2):
        if is_prime[n]:
            continue
        tested += 1
        found = False
        a = 0
        while 2 * a * a < n:
            if is_prime[n - 2 * a * a]:
                found = True
                break
            a += 1
        if found:
            passed += 1
        elif first_fail is None:
            first_fail = n
    return tested, passed, first_fail


def check_fermat_numbers(max_index: int) -> tuple[int, int, int | None, int | None]:
    passed = 0
    tested = 0
    first_fail_idx = None
    first_fail_val = None
    for idx in range(max_index + 1):
        tested += 1
        val = (1 << (1 << idx)) + 1
        if is_prime_exact(val):
            passed += 1
        elif first_fail_idx is None:
            first_fail_idx = idx
            first_fail_val = val
    return tested, passed, first_fail_idx, first_fail_val


def main() -> None:
    audit = audit_spec_fields(SPEC)
    is_prime = sieve_primes(6000)

    pol_pre_tested, pol_pre_passed, _ = check_polignac_erdos(125, is_prime)
    pol_all_tested, pol_all_passed, pol_fail = check_polignac_erdos(127, is_prime)

    gold_pre_tested, gold_pre_passed, _ = check_goldbach_other(5775, is_prime)
    gold_all_tested, gold_all_passed, gold_fail = check_goldbach_other(5777, is_prime)

    fermat_pre_tested, fermat_pre_passed, _, _ = check_fermat_numbers(4)
    fermat_all_tested, fermat_all_passed, fermat_fail_idx, fermat_fail_val = check_fermat_numbers(5)

    print("=== FORM-21173 Spec Audit Verification ===")
    print(f"Title: {SPEC['title']}")
    print(f"Statement length (chars): {audit['statement_length']}")
    print(f"Mathematical predicate tokens in statement: {audit['math_tokens_in_statement']}")
    print(f"Tier / adapter mismatch (tier1_formal vs exact_numeric_verifier): {audit['tier_adapter_mismatch']}")
    print(f"Disjunctive numeric bypass in criteria: {audit['disjunctive_bypass']}")
    print(f"Pending verifier repo: {audit['pending_verifier']}")
    print(f"Contributor-local compute only: {audit['local_only']}")
    print("")
    print("=== Quantitative Soundness Proof: Finite Exact Verification != Formal Proof ===")
    print(
        f"[Case 1: Erdos/Polignac n = p + 2^k] "
        f"Exact pass on odd [3, 125]: {pol_pre_passed}/{pol_pre_tested} "
        f"({100.0 * pol_pre_passed / pol_pre_tested:.1f}%, 0 approx error); "
        f"counterexample at n={pol_fail} ({pol_all_passed}/{pol_all_tested} pass)"
    )
    print(
        f"[Case 2: Odd composite n = p + 2*a^2] "
        f"Exact pass on odd composites [9, 5775]: {gold_pre_passed}/{gold_pre_tested} "
        f"({100.0 * gold_pre_passed / gold_pre_tested:.1f}%, 0 approx error); "
        f"counterexample at n={gold_fail} = 53*109 ({gold_all_passed}/{gold_all_tested} pass)"
    )
    print(
        f"[Case 3: Fermat numbers F_n = 2^(2^n)+1] "
        f"Exact pass on n in [0, 4]: {fermat_pre_passed}/{fermat_pre_tested} "
        f"({100.0 * fermat_pre_passed / fermat_pre_tested:.1f}%, 0 approx error); "
        f"counterexample at n={fermat_fail_idx} (F_5={fermat_fail_val}=641*6700417, "
        f"{fermat_all_passed}/{fermat_all_tested} pass)"
    )
    assert audit["math_tokens_in_statement"] == 0
    assert audit["tier_adapter_mismatch"]
    assert audit["disjunctive_bypass"]
    assert pol_pre_passed == pol_pre_tested and pol_fail == 127
    assert gold_pre_passed == gold_pre_tested and gold_fail == 5777
    assert fermat_pre_passed == fermat_pre_tested and fermat_fail_idx == 5
    print("CONCLUSION: Spec loophole quantitatively verified.")


if __name__ == "__main__":
    main()
