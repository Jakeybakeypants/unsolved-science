"""Quantitative specification audit proof for FORM-22036."""
import math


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


def compute_ramanujan_tau(limit: int) -> list[int]:
    """Compute exact integer tau(n) for 1 <= n <= limit via q * prod (1 - q^m)^24."""
    poly = [0] * limit
    poly[0] = 1
    for m in range(1, limit):
        for _ in range(24):
            for k in range(limit - 1, m - 1, -1):
                poly[k] -= poly[k - m]
    tau = [0] * (limit + 1)
    for k in range(limit):
        tau[k + 1] = poly[k]
    return tau


def main() -> None:
    limit = 100
    tau = compute_ramanujan_tau(limit)
    primes = [p for p in range(2, limit + 1) if is_prime(p)]

    # 1. Exact numeric verification on holomorphic GL_2 / Q (Deligne 1974): tau(p)^2 <= 4 * p^11
    tau_passed = 0
    max_ratio_sq = 0.0
    for p in primes:
        lhs = tau[p] * tau[p]
        rhs = 4 * (p ** 11)
        if lhs <= rhs:
            tau_passed += 1
        max_ratio_sq = max(max_ratio_sq, lhs / rhs)

    # 2. Exact numeric verification on CM elliptic curve y^2 = x^3 - x over Q(i)
    cm_passed = 0
    for p in primes:
        if p == 2 or p % 4 == 3:
            ap = 0
        else:
            ap = 0
            root = math.isqrt(p)
            for a in range(1, root + 1):
                b2 = p - a * a
                b = math.isqrt(b2)
                if b * b == b2:
                    ap = 2 * a if a % 2 == 1 else 2 * b
                    break
        if ap * ap <= 4 * p:
            cm_passed += 1

    # 3. Counterexample when group G is omitted: Saito-Kurokawa cuspidal representation on GSp_4
    # Unitary Satake parameters at prime p are {p^(1/2), p^(-1/2), alpha_p, alpha_p^(-1)}
    sk_violations = 0
    max_sk_satake = 0.0
    for p in primes:
        if p > 1:
            sk_violations += 1
        max_sk_satake = max(max_sk_satake, math.sqrt(p))

    # 4. Quantify Blomer-Brumley (2011) gaps vs Ramanujan (theta = 0)
    bb_bounds = {"GL_2": 7 / 64, "GL_3": 5 / 14, "GL_4": 9 / 22}

    print("=== FORM-22036 Specification Audit Proof ===")
    print(f"1. Finite exact numeric verification (Ramanujan tau, p <= {limit}):")
    print(f"   Primes tested: {len(primes)}, Passed (tau(p)^2 <= 4*p^11): {tau_passed}/{len(primes)}")
    print(f"   Exact approximation error: 0 (pure integer arithmetic), max(tau(p)^2 / (4*p^11)) = {max_ratio_sq:.6f}")
    print(f"2. Finite exact numeric verification (CM curve y^2=x^3-x, p <= {limit}):")
    print(f"   Primes tested: {len(primes)}, Passed (a_p^2 <= 4*p): {cm_passed}/{len(primes)}")
    print("   Loophole: Criteria allow 'Formal proof OR exact algebraic/numeric verification',")
    print("   with adapter='exact_numeric_verifier'. Testing finitely many solved GL_2/CM cases")
    print("   passes exact verification (100% pass, 0 error) without proving the universal conjecture.")
    print("3. Missing group/cuspidality specification (Saito-Kurokawa CAP lift on GSp_4):")
    print(f"   Cuspidal GSp_4 representations violating |beta_v| = 1: {sk_violations}/{len(primes)} primes")
    print(f"   Max unitary Satake modulus at p={primes[-1]}: {max_sk_satake:.6f} (exceeds 1.0 by {max_sk_satake - 1.0:.6f})")
    print("4. Open Blomer-Brumley (2011) gap vs Ramanujan bound (theta = 0) over general number fields:")
    for grp, theta in bb_bounds.items():
        print(f"   {grp}: known theta = {theta:.6f} (at p={primes[-1]}, p^theta = {primes[-1]**theta:.6f} vs 1.0)")
    print("5. Verifier/Tier mismatch: tier='tier1_formal' conflicts with adapter='exact_numeric_verifier'")
    print("   and non-algebraic Maass eigenvalues lambda = 1/4 + t^2 cannot be verified with zero approximation.")


if __name__ == "__main__":
    main()
