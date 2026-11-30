import math
import time


def sieve_primes(limit: int) -> list[int]:
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0:2] = b"\x00\x00"
    for p in range(2, int(limit ** 0.5) + 1):
        if is_prime[p]:
            is_prime[p * p : limit + 1 : p] = b"\x00" * ((limit - p * p) // p + 1)
    return [i for i, flag in enumerate(is_prime) if flag]


def has_small_mersenne_factor(p: int, k_max: int = 400) -> int | None:
    """Any factor of 2^p - 1 (odd prime p) has form 2*k*p + 1 and is +-1 (mod 8)."""
    m_bits = p
    for k in range(1, k_max + 1):
        q = 2 * k * p + 1
        if q.bit_length() >= m_bits and q >= (1 << p) - 1:
            break
        if (q & 7) not in (1, 7):
            continue
        if pow(2, p, q) == 1:
            return q
    return None


def is_mersenne_prime_exact(p: int) -> bool:
    if p == 2:
        return True
    if has_small_mersenne_factor(p) is not None:
        return False
    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % m
    return s == 0


def euler_mascheroni(n: int = 10000) -> float:
    harmonic = sum(1.0 / k for k in range(1, n + 1))
    return harmonic - math.log(n) - 1.0 / (2.0 * n) + 1.0 / (12.0 * n * n)


def main() -> None:
    t0 = time.perf_counter()
    spec = {
        "id": "MATH-10439",
        "subfield": "Analysis & PDEs",
        "scinet_subfield_id": "mathematics__analysis-pdes",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/math-10439",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
        "source": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics#Prime_numbers",
    }

    cutoff_x = 2300
    primes = sieve_primes(cutoff_x)
    mersenne_exponents = [p for p in primes if is_mersenne_prime_exact(p)]

    brute_checked = []
    for p in mersenne_exponents:
        if p <= 7:
            perf = (1 << (p - 1)) * ((1 << p) - 1)
            div_sum = sum(d for d in range(1, perf + 1) if perf % d == 0)
            assert div_sum == 2 * perf
            brute_checked.append((p, perf, div_sum))

    gamma = euler_mascheroni()
    lpw_coeff = math.exp(gamma) / math.log(2.0)
    observed_pi_m = len(mersenne_exponents)
    lpw_pred = lpw_coeff * math.log(cutoff_x)
    ratios = [math.sqrt(math.log(x)) / (lpw_coeff * math.log(x)) for x in (10**3, 10**6, 10**12, 10**24)]

    elapsed = time.perf_counter() - t0
    print("=== MATH-10439 Spec Audit Quantitative Proof ===")
    print("1. Verification Adapter / Criteria Loophole:")
    print(f"   adapter={spec['adapter']!r}, verifier_repo={spec['verifier_repo']!r}")
    print(f"   Exact zero-approximation Lucas-Lehmer search for p <= {cutoff_x} found {observed_pi_m} Mersenne primes:")
    print(f"   Exponents: {mersenne_exponents}")
    print(f"   Largest verified M_p has {((1 << mersenne_exponents[-1]) - 1).bit_length()} bits; brute-checked perfect numbers (p<=7): {brute_checked}")
    print(f"   Impossibility: finite exact numeric verification up to p <= {cutoff_x} yields identical witness counts")
    print(f"   under BOTH H_inf (infinitely many) and H_fin (finitely many with max p >= {mersenne_exponents[-1]}).")
    print("2. Statement Conflation (Infinitude vs. Lenstra-Pomerance-Wagstaff Conjecture):")
    print(f"   euler_gamma={gamma:.12f}, LPW constant e^gamma/ln(2)={lpw_coeff:.6f}")
    print(f"   At x={cutoff_x}: observed pi_M(x)={observed_pi_m}, LPW asymptotic (e^gamma/ln 2)*ln(x)={lpw_pred:.4f}")
    print(f"   Divergent counter-model pi_slow(x)=sqrt(ln x) -> inf has ratio pi_slow(x)/LPW(x) -> 0: {[round(r, 4) for r in ratios]}")
    print("   Hence qualitative infinitude is strictly weaker than the LPW conjecture.")
    print("3. Subfield Misclassification:")
    print(f"   Assigned subfield={spec['subfield']!r} ({spec['scinet_subfield_id']}) vs. source fragment '#Prime_numbers' (Number Theory).")
    print(f"Completed exact audit in {elapsed:.4f}s.")


if __name__ == "__main__":
    main()
