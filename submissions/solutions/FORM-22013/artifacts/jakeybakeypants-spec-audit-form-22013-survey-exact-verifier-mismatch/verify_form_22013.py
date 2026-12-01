import math


def sieve_spf(limit):
    spf = list(range(limit + 1))
    for i in range(2, math.isqrt(limit) + 1):
        if spf[i] == i:
            for j in range(i * i, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def distinct_prime_factors(n, spf):
    factors = []
    while n > 1:
        f = spf[n]
        factors.append(f)
        while n % f == 0:
            n //= f
    return factors


def is_primitive_root(a, p, factors_pm1):
    a_mod = a % p
    if a_mod == 0:
        return False
    pm1 = p - 1
    for q in factors_pm1:
        if pow(a_mod, pm1 // q, p) == 1:
            return False
    return True


def main():
    max_x = 100000
    checkpoints = [1000, 10000, 50000, 100000]
    spf = sieve_spf(max_x)
    primes = [n for n in range(2, max_x + 1) if spf[n] == n]

    print("=== FORM-22013 Quantitative Audit ===")
    print("1. Infinite-product truncation error in Artin's constant A:")
    artin_partials = {}
    prod = 1.0
    q_idx = 0
    for q_bound in [100, 1000, 10000, 100000]:
        while q_idx < len(primes) and primes[q_idx] <= q_bound:
            q = primes[q_idx]
            prod *= 1.0 - 1.0 / (q * (q - 1))
            q_idx += 1
        artin_partials[q_bound] = prod

    a_ref = artin_partials[100000]
    for q_bound in [100, 1000, 10000, 100000]:
        tail_est = 1.0 / (q_bound * math.log(q_bound))
        diff_from_ref = abs(artin_partials[q_bound] - a_ref)
        print(
            f"  Q={q_bound:6d}: A_Q={artin_partials[q_bound]:.10f}, "
            f"|A_Q - A_100k|={diff_from_ref:.3e}, approx_tail={tail_est:.3e}"
        )

    bases = [
        (2, 1.0, "valid base (a=2, c_a=1)"),
        (5, 20.0 / 19.0, "Hooley-corrected base (a=5, c_a=20/19)"),
        (-3, 6.0 / 5.0, "Hooley-corrected base (a=-3, c_a=6/5)"),
        (8, 3.0 / 5.0, "cube base (a=8=2^3, c_a=3/5)"),
        (-1, 0.0, "EXCLUDED base (a=-1, finite primitive-root primes)"),
        (9, 0.0, "EXCLUDED square (a=9=3^2, finite primitive-root primes)"),
    ]
    counts = {a: 0 for a, _, _ in bases}
    pi_x = 0
    cp_idx = 0

    print("\n2. Exact finite-prefix counts N_a(X) vs conjectured asymptotic densities:")
    for p in primes:
        pi_x += 1
        factors = distinct_prime_factors(p - 1, spf)
        for a, _, _ in bases:
            if is_primitive_root(a, p, factors):
                counts[a] += 1
        if p >= checkpoints[cp_idx] or p == primes[-1]:
            x_label = checkpoints[cp_idx]
            print(f"  [X = {x_label:6d}, pi(X) = {pi_x:4d}]")
            for a, corr, desc in bases:
                emp = counts[a] / pi_x
                target = corr * a_ref
                err = abs(emp - target)
                print(
                    f"    a={a:3d}: N_a(X)={counts[a]:4d}, emp={emp:.6f}, "
                    f"delta={target:.6f}, |emp-delta|={err:.6e}  ({desc})"
                )
            cp_idx += 1
            if cp_idx >= len(checkpoints):
                break

    naive_gap_5 = abs((20.0 / 19.0) * a_ref - a_ref)
    print("\n3. Summary of verification impossibilities:")
    print(f"  - Hooley correction gap for a=5 (|delta(5) - A|): {naive_gap_5:.6f}")
    print(f"  - Excluded bases still yield positive finite counts at X=100000: N_-1={counts[-1]}, N_9={counts[9]}")
    print("  - Every finite X has |emp - delta(a)| > 0, so zero-approximation numeric verification")
    print("    cannot confirm an asymptotic density over all primes or separate excluded bases via N_a(X)>0.")


if __name__ == "__main__":
    main()
