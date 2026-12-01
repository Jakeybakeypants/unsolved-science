import math
import time


def is_prime(n: int) -> bool:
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


def minimal_pell_solution(d_val: int) -> tuple[int, int]:
    a0 = math.isqrt(d_val)
    if a0 * a0 == d_val:
        raise ValueError("d_val must not be a perfect square")
    m = 0
    d = 1
    a = a0
    p_prev, p = 1, a0
    q_prev, q = 0, 1
    while p * p - d_val * q * q != 1:
        m = d * a - m
        d = (d_val - m * m) // d
        a = (a0 + m) // d
        p_prev, p = p, a * p + p_prev
        q_prev, q = q, a * q + q_prev
    return p, q


def main() -> None:
    t0 = time.perf_counter()

    # Loophole 1: tier1_formal paired with disjunctive exact_numeric_verifier criteria.
    # Bounded exact integer verification with zero approximation passes 100% of finite
    # prefixes on false universally quantified number-theory statements.
    prefix_limit = 200_000
    pell_d = 991
    passed_pell = 0
    for n in range(1, prefix_limit + 1):
        val = pell_d * n * n + 1
        r = math.isqrt(val)
        if r * r != val:
            passed_pell += 1

    x1, y1 = minimal_pell_solution(pell_d)
    counterexample_holds = x1 * x1 == pell_d * y1 * y1 + 1

    euler_limit = 40
    passed_euler = sum(1 for n in range(euler_limit) if is_prime(n * n + n + 41))
    euler_counter = 40 * 40 + 40 + 41

    # Loophole 2: Unspecified multi-problem target and pending verifier.
    spec = {
        "id": "FORM-20673",
        "title": "On some open problems",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20673",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    elapsed = time.perf_counter() - t0
    print("=== FORM-20673 Spec Audit Quantitative Repro ===")
    print(f"Title: {spec['title']} | Tier: {spec['tier']} | Adapter: {spec['adapter']}")
    print(f"Verifier repo: {spec['verifier_repo']} (uninstantiated placeholder)")
    print(
        f"[Test 1 - Pell D=991 non-square claim] Exact zero-approx prefix pass: "
        f"{passed_pell}/{prefix_limit} ({100.0 * passed_pell / prefix_limit:.2f}%)"
    )
    print(
        f"  Exact universal counterexample at y1={y1} ({len(str(y1))} digits): "
        f"x1^2 == 991*y1^2 + 1 -> {counterexample_holds}"
    )
    print(
        f"[Test 2 - Euler prime polynomial n^2+n+41] Exact zero-approx prefix pass: "
        f"{passed_euler}/{euler_limit} ({100.0 * passed_euler / euler_limit:.2f}%)"
    )
    print(
        f"  Counterexample at n=40: {euler_counter} = 41 * {euler_counter // 41} "
        f"(is_prime={is_prime(euler_counter)})"
    )
    print(
        "Conclusion: Allowing 'exact algebraic/numeric verification with zero approximation' "
        "under tier1_formal via exact_numeric_verifier cannot distinguish bounded checks "
        "from universal formal proofs, and no concrete problem predicate is specified."
    )
    print(f"Runtime: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
