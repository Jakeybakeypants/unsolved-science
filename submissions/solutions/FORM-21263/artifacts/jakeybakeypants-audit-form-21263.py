#!/opt/homebrew/bin/python3.12
"""Check exact monomial counterexamples to Yan and Gyllenberg's Theorem 5."""

import argparse
from fractions import Fraction
import json
from math import prod
from urllib.error import URLError
from urllib.request import urlopen

WORK = "W2620969953"
TITLE = "on an open problem of integral inequalities"


def exact_checks():
    # For f=x^(1/2), the printed k=0 derivative bound has coefficient p.
    p = Fraction(1, 2)
    derivative_coefficient = p
    lhs = 1 / (p * (p + 2) + 1)
    integral_f = 1 / (p + 1)
    lhs_squared = lhs**2
    rhs_squared = integral_f ** int(2 * (p + 1))
    if (derivative_coefficient, lhs_squared, rhs_squared) != (
        Fraction(1, 2), Fraction(16, 81), Fraction(8, 27)
    ) or lhs_squared >= rhs_squared:
        raise ValueError("Expected strict failure with equality in the derivative bound")
    print(f"k=0, p=1/2: LHS^2={lhs_squared} < RHS^2={rhs_squared}")

    # For f=C*x^p, the ratio before substituting the printed C is
    # C*(p+1)^(p-1). Raise to the denominator of p to stay rational.
    for k, p, expected in (
        (0, Fraction(1, 3), Fraction(9, 16)),
        (1, Fraction(3, 2), Fraction(2, 3)),
        (2, Fraction(8, 3), Fraction(3, 5)),
        (2, Fraction(3), Fraction(1)),
    ):
        order = p.denominator
        falling_factorial = prod(p - i for i in range(k + 1))
        bound_power = (falling_factorial**order
                       * (p - k + 1) ** int(order * (p - k - 1))
                       / (p + 1) ** int(order * (p - 1)))
        coefficient_power = bound_power / falling_factorial**order
        ratio_power = (coefficient_power * (p + 1) ** int(order * (p + 1))
                       / (p * (p + 2) + 1)**order)
        if ratio_power != expected or (ratio_power < 1) != (k < p < k + 1):
            raise ValueError("Unexpected exact monomial ratio")
        print(f"k={k}, p={p}: (LHS/RHS)^{order}={ratio_power}")


def check_source():
    with urlopen(f"https://api.openalex.org/works/{WORK}", timeout=15) as response:
        work = json.load(response)
    title = work["display_name"].rstrip(".").casefold()
    if work["id"] != f"https://openalex.org/{WORK}" or title != TITLE:
        raise ValueError("OpenAlex record does not match the cited paper")
    print(f"OpenAlex ID and title verified: {WORK}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Skip the OpenAlex lookup")
    args = parser.parse_args()
    exact_checks()
    if not args.offline:
        try:
            check_source()
        except (URLError, TimeoutError, ValueError, KeyError) as error:
            raise SystemExit(f"Live OpenAlex check failed: {error}") from error


if __name__ == "__main__":
    main()
