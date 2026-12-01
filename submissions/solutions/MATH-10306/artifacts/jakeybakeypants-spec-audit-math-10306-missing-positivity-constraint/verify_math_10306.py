from fractions import Fraction
import math


def frac_floor(y: Fraction) -> Fraction:
    """Standard number-theoretic fractional part: y - floor(y) in [0, 1)."""
    return y - Fraction(math.floor(y))


def frac_trunc(y: Fraction) -> Fraction:
    """Truncation-based fractional part: y - trunc(y) in (-1, 1)."""
    return y - Fraction(math.trunc(y))


def main() -> None:
    ratio = Fraction(3, 2)
    half = Fraction(1, 2)
    n_max = 200

    # 1. Exact counterexample x = 0 to the literal MATH-10306 statement
    x_zero = Fraction(0, 1)
    max_floor_zero = max(frac_floor(x_zero * (ratio ** n)) for n in range(1, n_max + 1))
    max_trunc_zero = max(frac_trunc(x_zero * (ratio ** n)) for n in range(1, n_max + 1))
    all_zero_lt_half = all(
        frac_floor(x_zero * (ratio ** n)) < half for n in range(1, n_max + 1)
    )
    print(f"[Counterexample x=0] Checked n=1..{n_max}:")
    print(f"  max floor-frac = {max_floor_zero}, max trunc-frac = {max_trunc_zero}")
    print(f"  all {{0*(3/2)^n}} < 1/2: {all_zero_lt_half} (identically 0 for all n >= 1)")

    # 2. Ambiguity for negative x under trunc vs floor conventions
    neg_samples = [Fraction(-1, 1), Fraction(-1, 3), Fraction(-7, 5), Fraction(-1, 100)]
    print(f"\n[Negative x ambiguity] Checked n=1..{n_max}:")
    for x in neg_samples:
        trunc_ok = sum(1 for n in range(1, n_max + 1) if frac_trunc(x * (ratio ** n)) < half)
        floor_ok = sum(1 for n in range(1, n_max + 1) if frac_floor(x * (ratio ** n)) < half)
        print(
            f"  x={str(x):>6}: trunc-frac < 1/2 for {trunc_ok}/{n_max} n; "
            f"floor-frac < 1/2 for {floor_ok}/{n_max} n"
        )

    # 3. Sample positive x > 0 (Mahler's intended domain) quickly fail {< 1/2}
    pos_samples = [Fraction(1, 1), Fraction(2, 3), Fraction(4, 9), Fraction(1, 100)]
    print("\n[Positive x > 0 behavior] First n >= 1 where {x*(3/2)^n}_floor >= 1/2:")
    for x in pos_samples:
        first_fail = next(
            (n for n in range(1, n_max + 1) if frac_floor(x * (ratio ** n)) >= half),
            None,
        )
        val = frac_floor(x * (ratio ** first_fail)) if first_fail is not None else None
        print(f"  x={str(x):>6}: first violation at n={first_fail}, {{x*(3/2)^n}}={val}")


if __name__ == "__main__":
    main()
