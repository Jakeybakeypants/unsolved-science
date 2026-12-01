import math


def repunit(b: int, n: int) -> int:
    return (pow(b, n) - 1) // (b - 1)


def is_prime_small(m: int) -> bool:
    if m < 2:
        return False
    if m % 2 == 0:
        return m == 2
    d = 3
    while d * d <= m:
        if m % d == 0:
            return False
        d += 2
    return True


def is_perfect_power_signed(b: int) -> bool:
    if b in (-1, 0, 1):
        return True
    abs_b = abs(b)
    for r in range(2, abs_b.bit_length() + 1):
        if b < 0 and r % 2 == 0:
            continue
        lo, hi = 1, abs_b
        while lo <= hi:
            mid = (lo + hi) // 2
            p = pow(mid, r)
            if p == abs_b:
                return True
            if p < abs_b:
                lo = mid + 1
            else:
                hi = mid - 1
    return False


def smallest_prime_factor(n: int) -> int:
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return d
    return n


def verify_sophie_germain_family(k: int, max_n: int = 200) -> dict:
    assert k >= 1 and k % 2 == 1
    b = -4 * pow(k, 4)
    assert not is_perfect_power_signed(b)
    assert b % 16 != 0, "Odd k means b = -4*k^4 is NOT of literal form -4*k*4 = -16*k"

    pos_primes = []
    neg_primes = []
    verified_composite = 0

    for n in range(1, max_n + 1):
        rn = repunit(b, n)
        if n == 1:
            assert rn == 1
            continue
        if n == 2:
            if k == 1:
                assert rn == -3 and is_prime_small(abs(rn))
                neg_primes.append((n, rn))
            else:
                f1 = 2 * k * k - 1
                f2 = 2 * k * k + 1
                assert f1 > 1 and f2 > 1 and f1 * f2 == abs(rn)
                verified_composite += 1
            continue
        if n % 2 == 0:
            m = n // 2
            abs_b = abs(b)
            a_val = pow(abs_b, m) - 1
            b_val = pow(abs_b, m) + 1
            d1 = math.gcd(a_val, abs_b + 1)
            d2 = math.gcd(b_val, abs_b + 1)
            assert d1 * d2 == abs_b + 1
            u, v = a_val // d1, b_val // d2
            assert u > 1 and v > 1 and u * v == abs(rn)
            verified_composite += 1
            continue

        p = smallest_prime_factor(n)
        if p < n:
            u = repunit(b, p)
            v = rn // u
            assert u > 1 and v > 1 and u * v == rn
            verified_composite += 1
        elif k == 1 and n == 3:
            assert rn == 13 and is_prime_small(rn)
            pos_primes.append((n, rn))
        else:
            r = (n - 1) // 2
            x = pow(2, r) * pow(k, n)
            f_minus = 2 * x * x - 2 * x + 1
            f_plus = 2 * x * x + 2 * x + 1
            denom = 4 * pow(k, 4) + 1
            d1 = math.gcd(f_minus, denom)
            d2 = math.gcd(f_plus, denom)
            assert d1 * d2 == denom
            u, v = f_minus // d1, f_plus // d2
            assert u > 1 and v > 1 and u * v == rn
            verified_composite += 1

    return {
        "k": k,
        "b": b,
        "mod_16": b % 16,
        "max_n": max_n,
        "pos_primes": pos_primes,
        "neg_primes": neg_primes,
        "verified_composite": verified_composite,
    }


def main() -> None:
    print("=== MATH-10459 Spec Audit Proof ===")
    print("Defect 1: Literal '-4k4' (-16*k) fails to exclude b = -4*k^4 for odd k.")
    for k in (1, 3, 5, 7):
        res = verify_sophie_germain_family(k, max_n=200)
        print(
            f"  k={k}, b={res['b']} (b mod 16 = {res['mod_16']} != 0, not perfect power): "
            f"pos_primes={res['pos_primes']}, neg_primes={res['neg_primes']}, "
            f"proven_composite_in_2..{res['max_n']}={res['verified_composite']}"
        )
    print("Defect 2: Sign/primality ambiguity for negative bases (e.g. b=-2).")
    neg_even_primes = [(n, repunit(-2, n)) for n in (2, 4, 6) if is_prime_small(abs(repunit(-2, n)))]
    print(f"  b=-2 even-index R_n(-2) with |R_n| prime: {neg_even_primes} (negative values!)")


if __name__ == "__main__":
    main()
