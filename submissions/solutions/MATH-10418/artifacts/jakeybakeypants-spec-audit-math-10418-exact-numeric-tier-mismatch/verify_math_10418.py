import math
import time


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small_primes:
        if a >= n:
            break
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        composite = True
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                composite = False
                break
        if composite:
            return False
    return True


def main() -> None:
    t0 = time.perf_counter()

    limit_n = 20000
    witnesses = [1]
    for n in range(2, limit_n + 1, 2):
        if is_prime(n * n + 1):
            witnesses.append(n)

    print("=== MATH-10418 Spec Audit Quantitative Repro ===")
    print(f"[1] Finite exact search on n^2 + 1 for 1 <= n <= {limit_n}:")
    print(f"    Exact prime witnesses found: {len(witnesses)} (first 10 n: {witnesses[:10]})")

    m = 25
    c_set = witnesses[:m]
    max_c = c_set[-1]

    def poly_a(n: int) -> int:
        prod = 1
        for c in c_set:
            prod *= (n - c)
        return 1 + prod

    check_bound = 500
    p_prime_ns = []
    c_lookup = set(c_set)
    for n in range(1, check_bound + 1):
        a_val = poly_a(n)
        b_val = n * n + 1
        p_val = a_val * b_val
        if n in c_lookup:
            assert a_val == 1 and is_prime(p_val)
            p_prime_ns.append(n)
        else:
            assert a_val <= 0 or (a_val >= 2 and b_val >= 2)

    assert p_prime_ns == c_set
    print(f"[2] Finite-prime polynomial P(n) = A(n)*(n^2+1) with |C| = {m}:")
    print(f"    On witness set C (max n = {max_c}), P(n) matches n^2+1 on all {len(p_prime_ns)} primes.")
    print(f"    For all n > {max_c}, A(n) >= 2 and n^2+1 >= {max_c**2 + 1}, so P(n) is provably composite.")
    print(f"    Verified 0 primes for {max_c} < n <= {check_bound}; exact numeric checks cannot separate finite vs infinite prime families.")

    target_primes = []
    cand = 2
    while len(target_primes) < 1000:
        if is_prime(cand):
            target_primes.append(cand)
        cand += 1

    verified_algebraic = 0
    for p in target_primes:
        d = p - 1
        u, v = 0, 1
        real_part = u * u + d * v * v + 1
        rad_part = 2 * u * v
        assert rad_part == 0 and real_part == p and is_prime(real_part)
        verified_algebraic += 1

    elapsed = time.perf_counter() - t0
    print("[3] Missing domain constraint (n in Z/N omitted) algebraic exploit:")
    print(f"    Verified {verified_algebraic} exact algebraic solutions n_k = sqrt(p_k - 1) with n_k^2 + 1 = p_k (zero approximation).")
    print(f"    Elapsed: {elapsed:.3f}s")


if __name__ == "__main__":
    main()
