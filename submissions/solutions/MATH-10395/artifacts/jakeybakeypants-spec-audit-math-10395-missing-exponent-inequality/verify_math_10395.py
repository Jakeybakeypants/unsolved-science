import math
from fractions import Fraction

STATEMENT = (
    "there are finitely many distinct solutions (a^m, b^n, c^k) to the equation "
    "a^m + b^n = c^k with a, b, c being positive coprime integers and m, n, k "
    "being positive integers satisfying 1/m + 1/n + 1/k ."
)


def verify_family(name, m, n, k, generator, limit=1000):
    seen = set()
    inv_sum = Fraction(1, m) + Fraction(1, n) + Fraction(1, k)
    sample = None
    for idx, (a, b, c) in enumerate(generator(limit)):
        assert a > 0 and b > 0 and c > 0
        assert math.gcd(a, b) == 1 and math.gcd(b, c) == 1 and math.gcd(a, c) == 1
        assert a**m + b**n == c**k
        triple = (a**m, b**n, c**k)
        seen.add(triple)
        if idx == 0:
            sample = (a, b, c, triple)
    print(
        f"{name}: exponents=({m},{n},{k}), 1/m+1/n+1/k={inv_sum} ({float(inv_sum):.4f}), "
        f"distinct_solutions_generated={len(seen)}, sample=(a={sample[0]}, b={sample[1]}, c={sample[2]}) -> {sample[3]}"
    )
    return len(seen)


def fam_linear(limit):
    for t in range(1, limit + 1):
        yield (1, t, t + 1)


def fam_pythagorean(limit):
    for j in range(1, limit + 1):
        u, v = 2 * j, 1
        yield (u * u - v * v, 2 * u * v, u * u + v * v)


def fam_223(limit):
    for j in range(1, limit + 1):
        u, v = 2 * j, 1
        a = abs(u * (u * u - 3 * v * v))
        b = abs(v * (3 * u * u - v * v))
        c = u * u + v * v
        yield (a, b, c)


def main():
    print("=== MATH-10395 Spec Audit: Missing Exponent Inequality ===")
    truncated = "satisfying 1/m + 1/n + 1/k ." in STATEMENT and "< 1" not in STATEMENT
    print(f"Statement truncated (missing '< 1' in '1/m + 1/n + 1/k < 1'): {truncated}")
    print()

    c1 = verify_family("Family 1 (linear)", 1, 1, 1, fam_linear, 1000)
    c2 = verify_family("Family 2 (primitive Pythagorean)", 2, 2, 2, fam_pythagorean, 1000)
    c3 = verify_family("Family 3 (higher exponents m,n,k>=2)", 2, 2, 3, fam_223, 1000)
    print(f"Total distinct pairwise-coprime solutions generated across 3 infinite families: {c1 + c2 + c3}")
    print()

    known_fc = [
        (1, 7, 2, 3, 3, 2),
        (2, 5, 7, 2, 3, 4),
        (7, 3, 13, 2, 2, 9),
        (2, 7, 17, 3, 71, 2),
        (3, 5, 11, 4, 122, 2),
        (33, 8, 1549034, 2, 15613, 3),
        (1414, 3, 2213459, 2, 65, 7),
        (9262, 3, 15312283, 2, 113, 7),
        (17, 7, 76271, 3, 21063928, 2),
        (43, 8, 96222, 3, 30042907, 2),
    ]
    for a, m, b, n, c, k in known_fc:
        assert a**m + b**n == c**k
        assert math.gcd(a, b) == 1 and math.gcd(b, c) == 1 and math.gcd(a, c) == 1
        assert Fraction(1, m) + Fraction(1, n) + Fraction(1, k) < 1
    print(f"Verified all {len(known_fc)} known Fermat-Catalan solutions with 1/m + 1/n + 1/k < 1.")
    print("Conclusion: Literal spec omits '< 1', making the conjecture trivially FALSE via infinite constructive families.")


if __name__ == "__main__":
    main()
