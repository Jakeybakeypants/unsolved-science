import math


SPEC = {
    "id": "FORM-21594",
    "title": "Solved and Unsolved Problems",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2017, 2 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21594",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "source_url": "https://doi.org/10.4171/news/105/14",
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    k = 5
    while k <= limit:
        if n % k == 0 or n % (k + 2) == 0:
            return False
        k += 6
    return True


def minimal_pell_solution(d: int) -> tuple[int, int]:
    a0 = math.isqrt(d)
    if a0 * a0 == d:
        raise ValueError("d must not be a perfect square")
    m, denom, a = 0, 1, a0
    p_prev, p = 1, a0
    q_prev, q = 0, 1
    while p * p - d * q * q != 1:
        m = denom * a - m
        denom = (d - m * m) // denom
        a = (a0 + m) // denom
        p_prev, p = p, a * p + p_prev
        q_prev, q = q, a * q + q_prev
    return p, q


def main() -> None:
    print("=== Spec Audit Repro for FORM-21594 ===")

    v = SPEC["verification"]
    has_pending_verifier = v["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = " or exact algebraic/numeric verification" in v["criteria"].lower()
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    title_includes_solved = "solved" in SPEC["title"].lower().split()
    local_only = v["compute_runs_on"] == "contributor_local"

    print(f"Title includes 'Solved': {title_includes_solved} ({SPEC['title']!r})")
    print(f"Verifier pending: {has_pending_verifier} ({v['verifier_repo']!r})")
    print(f"Tier/Adapter mismatch: {tier_adapter_mismatch} ({v['tier']} vs {v['adapter']})")
    print(f"Disjunctive formal-proof bypass in criteria: {has_or_bypass}")
    print(f"Compute runs on: {v['compute_runs_on']} (local_only={local_only})")

    fermat_prefix = [is_prime((1 << (1 << n)) + 1) for n in range(5)]
    f5 = (1 << (1 << 5)) + 1
    f5_factor = 641
    assert all(fermat_prefix)
    assert f5 % f5_factor == 0 and f5 // f5_factor == 6700417
    print(
        f"[False Universal Claim A] F_n prime for 0<=n<=4: "
        f"{sum(fermat_prefix)}/{len(fermat_prefix)} exact pass (100.0%), "
        f"fails at n=5 (F_5 = {f5_factor} * {f5 // f5_factor})."
    )

    euler_prefix = [is_prime(n * n + n + 41) for n in range(40)]
    n40_val = 40 * 40 + 40 + 41
    assert all(euler_prefix)
    assert not is_prime(n40_val) and n40_val == 41 * 41
    print(
        f"[False Universal Claim B] n^2+n+41 prime for 0<=n<=39: "
        f"{sum(euler_prefix)}/{len(euler_prefix)} exact pass (100.0%), "
        f"fails at n=40 (1681 = 41^2)."
    )

    bound = 200_000
    passed = 0
    for y in range(1, bound + 1):
        val = 991 * y * y + 1
        r = math.isqrt(val)
        if r * r != val:
            passed += 1
    x_min, y_min = minimal_pell_solution(991)
    residual = x_min * x_min - (991 * y_min * y_min + 1)
    assert passed == bound
    assert residual == 0 and y_min > bound
    print(
        f"[False Universal Claim C] 991*y^2+1 non-square for 1<=y<={bound}: "
        f"{passed}/{bound} exact pass (100.0%), "
        f"yet exact minimal counterexample exists at y={y_min} "
        f"(digits={len(str(y_min))}, exact residual={residual})."
    )

    euler_k5_lhs = 27**5 + 84**5 + 110**5 + 133**5
    euler_k5_rhs = 144**5
    assert euler_k5_lhs - euler_k5_rhs == 0
    print(
        f"[Solved Identity Cherry-Pick] 27^5+84^5+110^5+133^5 - 144^5 = "
        f"{euler_k5_lhs - euler_k5_rhs} (passes exact_numeric_verifier with 0 error)."
    )

    assert (
        has_pending_verifier
        and has_or_bypass
        and tier_adapter_mismatch
        and title_includes_solved
        and local_only
    )
    print("AUDIT RESULT: CONFIRMED SPEC LOOPHOLE (5 structural + quantitative defects).")


if __name__ == "__main__":
    main()
