import math
import time


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def solve_pell_cf(D: int) -> tuple[int, int]:
    m, d, a0 = 0, 1, math.isqrt(D)
    a = a0
    num1, num = 1, a0
    den1, den = 0, 1
    while num * num - D * den * den != 1:
        m = d * a - m
        d = (D - m * m) // d
        a = (a0 + m) // d
        num1, num = num, a * num + num1
        den1, den = den, a * den + den1
    return num, den


def exact_numeric_verifier(lhs: int, rhs: int) -> bool:
    # Simulates exact_numeric_verifier: zero approximation error required
    return lhs == rhs


def main() -> None:
    t0 = time.perf_counter()

    spec = {
        "id": "FORM-21716",
        "title": "Some Famous Unsolved Problems",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21716",
        "compute_runs_on": "contributor_local",
        "statement": (
            "Peer-reviewed open frontier (2009, 0 citations) in Mathematics > "
            "Number Theory. Ready for anti-loophole formalization, benchmarking, "
            "or verifiable breakthroughs."
        ),
    }
    print("=== FORM-21716 Spec Audit Quantitative Repro ===")
    print(f"Title: {spec['title']!r} (plural/unspecified target)")
    print(f"Tier vs Adapter: {spec['tier']} paired with {spec['adapter']}")
    print(f"Verifier status: {spec['verifier_repo']} (runs on {spec['compute_runs_on']})")
    print(f"Statement length: {len(spec['statement'])} chars, 0 formal symbols/equations")

    euler_poly_passes = sum(1 for n in range(40) if is_prime(n * n + n + 41))
    euler_poly_fail_val = 40 * 40 + 40 + 41
    print(
        f"\n[Exploit 1] Euler prime polynomial n^2 + n + 41 for n in [0, 39]: "
        f"{euler_poly_passes}/40 exact passes (100.0%, 0 approx error), "
        f"but FALSE at n=40 ({euler_poly_fail_val} = 41 * {euler_poly_fail_val // 41})."
    )

    fermat_passes = sum(1 for n in range(5) if is_prime((1 << (1 << n)) + 1))
    f5 = (1 << 32) + 1
    print(
        f"[Exploit 2] Fermat numbers F_n = 2^(2^n) + 1 for n in [0, 4]: "
        f"{fermat_passes}/5 exact passes (100.0%, 0 approx error), "
        f"but FALSE at n=5 ({f5} = 641 * {f5 // 641})."
    )

    pell_bound = 100_000
    pell_passes = sum(
        1 for y in range(1, pell_bound + 1) if math.isqrt(991 * y * y + 1) ** 2 != 991 * y * y + 1
    )
    x1, y1 = solve_pell_cf(991)
    assert exact_numeric_verifier(x1 * x1 - 991 * y1 * y1, 1)
    print(
        f"[Exploit 3] Claim '991*y^2 + 1 is never a square' for y in [1, {pell_bound}]: "
        f"{pell_passes}/{pell_bound} exact passes (100.0%, 0 approx error), "
        f"yet FALSE at y = {y1} (exact x^2 - 991*y^2 = 1 verified)."
    )

    lhs = 27**5 + 84**5 + 110**5 + 133**5
    rhs = 144**5
    passed_exact = exact_numeric_verifier(lhs, rhs)
    print(
        f"[Exploit 4] Unconstrained exact_numeric_verifier check "
        f"(27^5 + 84^5 + 110^5 + 133^5 == 144^5): passed={passed_exact}, abs_err={abs(lhs - rhs)}."
    )

    elapsed = time.perf_counter() - t0
    print(f"\nCompleted in {elapsed:.4f}s (<5s budget). Loophole confirmed.")


if __name__ == "__main__":
    main()
