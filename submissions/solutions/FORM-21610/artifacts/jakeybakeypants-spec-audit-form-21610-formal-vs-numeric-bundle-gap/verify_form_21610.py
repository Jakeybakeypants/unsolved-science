import math


def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    limit = math.isqrt(n)
    d = 3
    while d <= limit:
        if n % d == 0:
            return False
        d += 2
    return True


def is_square_exact(n: int) -> bool:
    r = math.isqrt(n)
    return r * r == n


def solve_pell_exact(d_val: int) -> tuple[int, int]:
    a0 = math.isqrt(d_val)
    m, d, a = 0, 1, a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    while p_curr * p_curr - d_val * q_curr * q_curr != 1:
        m = d * a - m
        d = (d_val - m * m) // d
        a = (a0 + m) // d
        p_prev, p_curr = p_curr, a * p_curr + p_prev
        q_prev, q_curr = q_curr, a * q_curr + q_prev
    return p_curr, q_curr


def main() -> None:
    spec = {
        "id": "FORM-21610",
        "title": "Thirty-Six Unsolved Problems in Number Theory",
        "statement": (
            "Peer-reviewed open frontier (2000, 1 citations) in Mathematics "
            "Number Theory. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21610",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }

    print("=== FORM-21610 Specification Audit ===")
    titled_problems = 36
    defined_problems_in_statement = 0
    has_or_bypass = " or " in spec["criteria"].lower()
    has_pending_verifier = "pending" in spec["verifier_repo"]
    is_local_only = spec["compute_runs_on"] == "contributor_local"

    print(f"Titled problem count         : {titled_problems}")
    print(f"Problems defined in statement: {defined_problems_in_statement}")
    print(f"Min ambiguous target share   : {1 / titled_problems:.4%} (1/{titled_problems})")
    print(f"Tier / Adapter mismatch      : {spec['tier']} vs {spec['adapter']}")
    print(f"Disjunctive criteria bypass  : {has_or_bypass}")
    print(f"Pending verifier repo        : {has_pending_verifier} ({spec['verifier_repo']})")
    print(f"Local-only verifier execution: {is_local_only}")

    # 1. Euler's prime-generating polynomial: n^2 + n + 41
    euler_bound = 40
    euler_passes = sum(1 for n in range(euler_bound) if is_prime_exact(n * n + n + 41))
    euler_fail_val = 40 * 40 + 40 + 41
    print(
        f"[Counterexample 1] Euler n^2+n+41 prime for 0<=n<40: "
        f"{euler_passes}/{euler_bound} ({euler_passes / euler_bound:.1%}) exact pass; "
        f"fails at n=40 ({euler_fail_val} = 41^2, prime={is_prime_exact(euler_fail_val)})"
    )

    # 2. Fermat numbers: F_n = 2^(2^n) + 1
    fermat_bound = 5
    fermat_passes = sum(1 for n in range(fermat_bound) if is_prime_exact((1 << (1 << n)) + 1))
    f5 = (1 << (1 << 5)) + 1
    print(
        f"[Counterexample 2] Fermat 2^(2^n)+1 prime for 0<=n<5: "
        f"{fermat_passes}/{fermat_bound} ({fermat_passes / fermat_bound:.1%}) exact pass; "
        f"fails at n=5 ({f5} = 641 * {f5 // 641}, exact_rem={f5 % 641})"
    )

    # 3. Pell equation false universal claim: forall n>=1, 991*n^2 + 1 is non-square
    pell_d = 991
    pell_bound = 200_000
    pell_passes = sum(
        1 for n in range(1, pell_bound + 1) if not is_square_exact(pell_d * n * n + 1)
    )
    m_sol, n_sol = solve_pell_exact(pell_d)
    residual = m_sol * m_sol - pell_d * n_sol * n_sol
    print(
        f"[Counterexample 3] 991*n^2+1 non-square for 1<=n<={pell_bound}: "
        f"{pell_passes}/{pell_bound} ({pell_passes / pell_bound:.1%}) exact pass; "
        f"counterexample exists at n={n_sol} ({len(str(n_sol))} digits), "
        f"m^2 - 991*n^2 = {residual}"
    )

    assert euler_passes == 40 and not is_prime_exact(euler_fail_val)
    assert fermat_passes == 5 and f5 % 641 == 0
    assert pell_passes == pell_bound and residual == 1 and n_sol > pell_bound
    print("PROOF RESULT: exact_numeric_verifier passes 100% on bounded prefixes of false universal claims.")


if __name__ == "__main__":
    main()
