import math
import time


SPEC = {
    "id": "FORM-21174",
    "title": "Notes About Open Problems in Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2014, 0 citations) in Mathematics > Number Theory. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21174",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    k = 5
    limit = math.isqrt(n)
    while k <= limit:
        if n % k == 0 or n % (k + 2) == 0:
            return False
        k += 6
    return True


def minimal_pell_y(d_val: int) -> tuple[int, int]:
    """Exact continued-fraction solver for x^2 - D*y^2 = 1 (pure int)."""
    a0 = math.isqrt(d_val)
    if a0 * a0 == d_val:
        raise ValueError("D must be non-square")
    m = 0
    d = 1
    a = a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    while p_curr * p_curr - d_val * q_curr * q_curr != 1:
        m = d * a - m
        d = (d_val - m * m) // d
        a = (a0 + m) // d
        p_next = a * p_curr + p_prev
        q_next = a * q_curr + q_prev
        p_prev, p_curr = p_curr, p_next
        q_prev, q_curr = q_curr, q_next
    return p_curr, q_curr


def main() -> None:
    t0 = time.perf_counter()

    # 1. Audit problem statement & verifier specification
    math_tokens = ["=", "<", ">", "forall", "exists", "prime", "conjecture", "theorem"]
    stmt_lower = SPEC["statement"].lower()
    stmt_body = stmt_lower.replace("mathematics > number theory", "")
    found_tokens = [tok for tok in math_tokens if tok in stmt_body]

    has_or_bypass = " or exact algebraic/numeric verification" in SPEC["criteria"].lower()
    is_pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )

    print("=== FORM-21174 Specification Audit ===")
    print(f"Title: {SPEC['title']}")
    print(f"Statement length: {len(SPEC['statement'])} chars")
    print(f"Concrete mathematical predicates/symbols in statement: {len(found_tokens)}")
    print(f"Tier vs Adapter: {SPEC['tier']} vs {SPEC['adapter']} (mismatch={tier_adapter_mismatch})")
    print(f"Verifier status: {SPEC['verifier_repo']} (pending={is_pending_verifier})")
    print(f"Criteria disjunctive formal-proof bypass present: {has_or_bypass}")
    print()

    # 2. Quantitative proof of soundness gap:
    # Exact numeric verification with zero approximation passes 100% on finite prefixes
    # of false universally quantified number-theory claims.
    print("=== Quantitative Exact-Numeric Soundness Gap ===")

    # Example A: Euler's prime-generating polynomial n^2 + n + 41
    euler_prefix = 40
    euler_passes = sum(1 for n in range(euler_prefix) if is_prime(n * n + n + 41))
    n_fail_euler = 40
    val_fail_euler = n_fail_euler * n_fail_euler + n_fail_euler + 41
    print(
        f"[Claim A] 'forall n >= 0, n^2 + n + 41 is prime': "
        f"exact_numeric_verifier passes {euler_passes}/{euler_prefix} "
        f"({100.0 * euler_passes / euler_prefix:.1f}%), "
        f"counterexample at n={n_fail_euler}: {val_fail_euler} = 41 * {val_fail_euler // 41}"
    )

    # Example B: Fermat prime conjecture 2^(2^n) + 1
    fermat_prefix = 5
    fermat_passes = sum(1 for n in range(fermat_prefix) if is_prime((1 << (1 << n)) + 1))
    f5 = (1 << 32) + 1
    print(
        f"[Claim B] 'forall n >= 0, F_n = 2^(2^n) + 1 is prime': "
        f"exact_numeric_verifier passes {fermat_passes}/{fermat_prefix} "
        f"({100.0 * fermat_passes / fermat_prefix:.1f}%), "
        f"counterexample at n=5: F_5={f5}, F_5 mod 641 = {f5 % 641}"
    )

    # Example C: Pell-type non-square claim: forall n >= 1, 991*n^2 + 1 is not a square
    bound = 100_000
    pell_passes = 0
    for n in range(1, bound + 1):
        val = 991 * n * n + 1
        r = math.isqrt(val)
        if r * r != val:
            pell_passes += 1
    x_min, y_min = minimal_pell_y(991)
    check_sq = math.isqrt(991 * y_min * y_min + 1)
    assert check_sq * check_sq == 991 * y_min * y_min + 1
    assert check_sq == x_min
    print(
        f"[Claim C] 'forall n >= 1, 991*n^2 + 1 is non-square': "
        f"exact_numeric_verifier passes {pell_passes}/{bound} "
        f"({100.0 * pell_passes / bound:.1f}%), "
        f"true minimal counterexample at n={y_min} ({len(str(y_min))} digits)"
    )

    elapsed = time.perf_counter() - t0
    print()
    print(
        f"Summary: 3/3 false universal claims pass 100.0% under exact integer "
        f"verification with zero approximation on bounded checks (elapsed={elapsed:.3f}s)."
    )


if __name__ == "__main__":
    main()
