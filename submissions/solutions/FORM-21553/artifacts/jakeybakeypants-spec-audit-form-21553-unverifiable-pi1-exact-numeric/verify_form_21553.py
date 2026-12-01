import cmath
import math


def mobius_sieve(limit: int) -> list[int]:
    mu = [0] * (limit + 1)
    mu[1] = 1
    for i in range(1, limit + 1):
        val = mu[i]
        if val != 0:
            for j in range(2 * i, limit + 1, i):
                mu[j] -= val
    return mu


def divisor_sum_sieve(limit: int) -> list[int]:
    sigma = [0] * (limit + 1)
    for d in range(1, limit + 1):
        for m in range(d, limit + 1, d):
            sigma[m] += d
    return sigma


def zeta_via_eta(s: complex, terms: int) -> complex:
    eta = 0j
    for n in range(1, terms + 1):
        sign = 1.0 if (n % 2 == 1) else -1.0
        eta += sign * cmath.exp(-s * math.log(n))
    denom = 1.0 - cmath.exp((1.0 - s) * math.log(2.0))
    return eta / denom


def zeta_naive_dirichlet(s: complex, terms: int) -> complex:
    total = 0j
    for n in range(1, terms + 1):
        total += cmath.exp(-s * math.log(n))
    return total


def main() -> None:
    limit = 20000
    print("=== Spec Audit Repro for FORM-21553 (Riemann Hypothesis) ===")

    # 1. Exact integer prefix check passes 100% on a KNOWN FALSE conjecture (Mertens)
    mu = mobius_sieve(limit)
    mertens = 0
    mertens_passes = 0
    max_mertens_ratio = 0.0
    for x in range(1, limit + 1):
        mertens += mu[x]
        if x >= 2:
            if mertens * mertens < x:
                mertens_passes += 1
            ratio = abs(mertens) / math.sqrt(x)
            if ratio > max_mertens_ratio:
                max_mertens_ratio = ratio

    total_mertens = limit - 1
    print(
        f"[1] Exact integer check of FALSE Mertens conjecture (M(x)^2 < x, 2 <= x <= {limit}): "
        f"{mertens_passes}/{total_mertens} passed ({100.0 * mertens_passes / total_mertens:.2f}%), "
        f"max |M(x)|/sqrt(x) = {max_mertens_ratio:.4f}"
    )

    # 2. Finite numeric check of Robin's RH criterion passes 100% for 5041 <= n <= 20000
    #    yet cannot verify the infinite universal quantifier.
    sigma = divisor_sum_sieve(limit)
    euler_gamma = 0.57721566490153286060651209
    exp_gamma = math.exp(euler_gamma)
    robin_start = 5041
    robin_passes = 0
    max_robin_ratio = 0.0
    for n in range(robin_start, limit + 1):
        bound = exp_gamma * n * math.log(math.log(n))
        if sigma[n] < bound:
            robin_passes += 1
        ratio = sigma[n] / (n * math.log(math.log(n)))
        if ratio > max_robin_ratio:
            max_robin_ratio = ratio

    total_robin = limit - robin_start + 1
    print(
        f"[2] Finite check of Robin's RH criterion ({robin_start} <= n <= {limit}): "
        f"{robin_passes}/{total_robin} passed ({100.0 * robin_passes / total_robin:.2f}%), "
        f"max sigma(n)/(n log log n) = {max_robin_ratio:.6f} < e^gamma = {exp_gamma:.6f}"
    )

    # 3. Direct zeta(s) evaluation requires approximation and fails zero-approximation criteria
    gamma_1 = 14.134725141734693790457251983562
    s_1 = complex(0.5, gamma_1)
    print(f"[3] Residual |zeta_M(s_1)| at first non-trivial zero s_1 = 0.5 + {gamma_1:.6f}i:")
    for terms in (100, 1000, 10000):
        z_eta = zeta_via_eta(s_1, terms)
        z_dir = zeta_naive_dirichlet(s_1, terms)
        print(
            f"    M={terms:5d}: |zeta_eta(s_1)| = {abs(z_eta):.6e} (non-zero residual), "
            f"|zeta_dirichlet(s_1)| = {abs(z_dir):.6e} (divergent without analytic continuation)"
        )

    print(
        "CONCLUSION: FORM-21553 allows 'exact algebraic/numeric verification with zero approximation' "
        "via exact_numeric_verifier (currently pending), which (a) cannot separate true from false "
        "Pi_1^0 universal statements via finite prefixes, (b) is impossible without approximation for "
        "transcendental zeta(s) zeros, and (c) lacks any concrete formal target in its generic statement."
    )


if __name__ == "__main__":
    main()
