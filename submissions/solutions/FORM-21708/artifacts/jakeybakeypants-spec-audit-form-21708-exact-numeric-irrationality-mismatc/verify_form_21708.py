"""
Spec Audit Repro for FORM-21708:
Demonstrates why pairing tier1_formal ('On Irrationality of 2^e') with
adapter='exact_numeric_verifier' and criteria allowing 'exact algebraic/numeric
verification with zero approximation' is mathematically unsound.

Using 100% exact rational interval arithmetic (fractions.Fraction, zero floats),
we enclose 2^e in arbitrarily tight intervals [L, U] and explicitly construct
exact rationals p/q inside (L, U) at every precision level, proving that finite
exact numeric verification cannot distinguish 2^e from a rational number.
"""

from fractions import Fraction
import math


def exact_e_bounds(n: int) -> tuple[Fraction, Fraction]:
    """Exact rational bounds L < e < U via Taylor series of exp(1)."""
    lo = Fraction(0)
    for k in range(n + 1):
        lo += Fraction(1, math.factorial(k))
    rem = Fraction(n + 2, (n + 1) * math.factorial(n + 1))
    return lo, lo + rem


def exact_ln2_bounds(m: int) -> tuple[Fraction, Fraction]:
    """Exact rational bounds L < ln(2) < U via atanh(1/3) series."""
    lo = Fraction(0)
    for k in range(m + 1):
        lo += Fraction(2, (2 * k + 1) * (3 ** (2 * k + 1)))
    rem = Fraction(9, 4 * (2 * m + 3) * (3 ** (2 * m + 3)))
    return lo, lo + rem


def exact_two_pow_e_bounds(n: int, m: int, cap: int) -> tuple[Fraction, Fraction]:
    """Exact rational bounds L < 2^e = exp(e * ln 2) < U with zero floats."""
    e_lo, e_hi = exact_e_bounds(n)
    ln2_lo, ln2_hi = exact_ln2_bounds(m)
    x_lo_raw = e_lo * ln2_lo
    x_hi_raw = e_hi * ln2_hi

    scale = 10 ** 52
    x_lo = Fraction((x_lo_raw.numerator * scale) // x_lo_raw.denominator, scale)
    x_hi = Fraction((x_hi_raw.numerator * scale) // x_hi_raw.denominator + 1, scale)
    assert x_lo <= x_lo_raw < x_hi_raw < x_hi < 2

    exp_lo = Fraction(0)
    exp_hi_partial = Fraction(0)
    x_lo_pow = Fraction(1)
    x_hi_pow = Fraction(1)
    fact = 1
    for k in range(cap + 1):
        if k > 0:
            x_lo_pow *= x_lo
            x_hi_pow *= x_hi
            fact *= k
        exp_lo += x_lo_pow / fact
        exp_hi_partial += x_hi_pow / fact

    next_pow = x_hi_pow * x_hi
    next_fact = fact * (cap + 1)
    rem = (next_pow / next_fact) * Fraction(cap + 2, 1) / (Fraction(cap + 2, 1) - x_hi)
    exp_hi = exp_hi_partial + rem
    assert exp_lo < exp_hi
    return exp_lo, exp_hi


def simplest_rational_between(lo: Fraction, hi: Fraction) -> Fraction:
    """Return the unique rational p/q in (lo, hi) with minimal denominator q."""
    assert 0 <= lo < hi
    terms = []
    a, b = lo, hi
    while True:
        k = a.numerator // a.denominator
        af = a - k
        bf = b - k
        if bf > 1:
            terms.append(k + 1)
            break
        if af == 0:
            q = bf.denominator // bf.numerator + 1
            terms.append(k)
            terms.append(q)
            break
        terms.append(k)
        a, b = Fraction(1) / bf, Fraction(1) / af

    val = Fraction(terms[-1])
    for t in reversed(terms[:-1]):
        val = Fraction(t) + Fraction(1) / val
    return val


def sci_approx(frac: Fraction) -> str:
    """Format a positive Fraction in approximate scientific notation using ints only."""
    if frac == 0:
        return "0"
    num, den = frac.numerator, frac.denominator
    exp10 = len(str(num)) - len(str(den))
    if exp10 <= 3:
        scaled_int = (num * (10 ** (3 - exp10))) // den
    else:
        scaled_int = (num * 1000) // (den * (10 ** exp10))
    if scaled_int < 1000:
        exp10 -= 1
        if exp10 <= 3:
            scaled_int = (num * (10 ** (3 - exp10))) // den
        else:
            scaled_int = (num * 1000) // (den * (10 ** exp10))
    whole = scaled_int // 1000
    dec = scaled_int % 1000
    return f"{whole}.{dec:03d}e{exp10:+d}"


def decimal_prefix(frac: Fraction, digits: int = 30) -> str:
    """Exact truncated decimal string of a positive Fraction."""
    scale = 10 ** digits
    val = (frac.numerator * scale) // frac.denominator
    int_part = val // scale
    frac_part = str(val % scale).zfill(digits)
    return f"{int_part}.{frac_part}"


def main() -> None:
    print("=== FORM-21708 Spec Audit Repro ===")
    print("Title: 'Unsolved Problem in Analysis :On Irrationlity of 2^e'")
    print("Spec tier: tier1_formal | adapter: exact_numeric_verifier")
    print("Spec verifier_repo: verifiers/pending/form-21708")
    print()

    configs = [
        (15, 15, 25),
        (25, 25, 35),
        (35, 35, 45),
        (48, 48, 58),
    ]

    for n, m, cap in configs:
        lo, hi = exact_two_pow_e_bounds(n, m, cap)
        width = hi - lo
        q_witness = simplest_rational_between(lo, hi)
        mid_witness = (lo + hi) / 2
        assert lo < q_witness < hi
        assert lo < mid_witness < hi
        print(
            f"[n={n}, m={m}, K={cap}] width = {sci_approx(width)} | "
            f"2^e prefix = {decimal_prefix(lo, 20)} | "
            f"min_den_rational q_digits = {len(str(q_witness.denominator))} | "
            f"in_interval = True"
        )

    lo_fine, hi_fine = exact_two_pow_e_bounds(48, 48, 58)
    q_fine = simplest_rational_between(lo_fine, hi_fine)
    assert lo_fine < q_fine < hi_fine
    print()
    print("Finest exact rational enclosure (zero floating-point error):")
    print(f"  Interval width U - L : {sci_approx(hi_fine - lo_fine)}")
    print(f"  2^e decimal (45 d.p.): {decimal_prefix(lo_fine, 45)}")
    print(f"  Witness p/q decimal  : {decimal_prefix(q_fine, 45)}")
    print(f"  Witness denominator q: {q_fine.denominator}")
    print(f"  Exact check L < p/q < U: {lo_fine < q_fine < hi_fine}")
    print()
    print("Conclusion:")
    print("  1. Every finite exact rational enclosure [L, U] of 2^e contains")
    print("     infinitely many rationals p/q (explicitly constructed above)")
    print("     as well as infinitely many irrationals.")
    print("  2. Thus adapter='exact_numeric_verifier' is mathematically incapable")
    print("     of deciding irrationality of 2^e, contradicting tier1_formal.")
    print("  3. The disjunctive criteria ('Formal proof ... or exact")
    print("     algebraic/numeric verification') allows bypassing formal proof,")
    print("     while the statement is an unformalized stub and verifier_repo is pending.")


if __name__ == "__main__":
    main()
