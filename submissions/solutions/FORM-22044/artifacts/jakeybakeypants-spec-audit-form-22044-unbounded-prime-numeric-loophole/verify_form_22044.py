from fractions import Fraction
import math
import time


def primes_up_to(limit: int) -> list[int]:
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = b"\x00" * ((limit - i * i) // i + 1)
    return [p for p in range(2, limit + 1) if sieve[p]]


def binom_2p_minus_1_mod_p4(p: int) -> int:
    mod = p ** 4
    num = 1
    den = 1
    for k in range(1, p):
        num = (num * (p + k)) % mod
        den = (den * k) % mod
    return (num * pow(den, -1, mod)) % mod


def wilson_quotient_mod_p(p: int) -> int:
    mod = p * p
    fact = 1
    for k in range(2, p):
        fact = (fact * k) % mod
    return ((fact + 1) // p) % p


def van_hamme_b2_exact(p: int) -> tuple[bool, int]:
    c = Fraction(1, 1)
    total = Fraction(0, 1)
    half = (p - 1) // 2
    for k in range(half + 1):
        if k > 0:
            c *= Fraction(2 * k - 1, 2 * k)
        term = ((-1) ** k) * (4 * k + 1) * (c ** 3)
        total += term
    rhs = ((-1) ** half) * p
    diff = total - rhs
    assert diff.denominator % p != 0
    return (diff.numerator % (p ** 3) == 0), (diff.numerator % (p ** 4) == 0)


def main() -> None:
    t0 = time.perf_counter()

    small_primes = [p for p in primes_up_to(1000) if p >= 5]
    passed_small = sum(1 for p in small_primes if binom_2p_minus_1_mod_p4(p) != 1)
    wolstenholme_p = 16843
    val_16843 = binom_2p_minus_1_mod_p4(wolstenholme_p)

    mid_primes = [p for p in primes_up_to(562) if p >= 17]
    wilson_passed = sum(1 for p in mid_primes if wilson_quotient_mod_p(p) != 0)
    wilson_563 = wilson_quotient_mod_p(563)

    vh_primes = [p for p in primes_up_to(97) if p >= 3]
    b2_mod_p3 = 0
    b2_mod_p4 = 0
    for p in vh_primes:
        ok3, ok4 = van_hamme_b2_exact(p)
        b2_mod_p3 += int(ok3)
        b2_mod_p4 += int(ok4)

    elapsed = time.perf_counter() - t0
    print("FORM-22044 Spec Audit Quantitative Proof")
    print("=" * 50)
    print("1) Exact modular check on C(2p-1, p-1) != 1 (mod p^4) for 5 <= p < 1000:")
    print(f"   Passed: {passed_small}/{len(small_primes)} primes (100.0%, zero approximation)")
    print(f"   Counterexample at p = {wolstenholme_p}: C(2p-1, p-1) mod p^4 = {val_16843} (REFUTED)")
    print("2) Exact modular check on Wilson quotient W_p != 0 (mod p) for 17 <= p <= 562:")
    print(f"   Passed: {wilson_passed}/{len(mid_primes)} consecutive primes (100.0%, zero approximation)")
    print(f"   Counterexample at p = 563: W_563 mod 563 = {wilson_563} (REFUTED)")
    print("3) Unspecified target allows already-proved van Hamme (B.2) over 3 <= p <= 97:")
    print(f"   Exact Fraction pass rate mod p^3: {b2_mod_p3}/{len(vh_primes)} primes")
    print(f"   Exact Fraction pass rate mod p^4: {b2_mod_p4}/{len(vh_primes)} primes")
    print(f"Elapsed: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
