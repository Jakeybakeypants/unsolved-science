#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21255."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1038/s42004-021-00571-6'
TITLE = 'Open questions on physical chemistry of crystal growth from congruent melts'


def verify_fixture():
    # Cancel the nonzero scale (1+t) symbolically. The polynomials
    # below verify equality after clearing the common denominator.
    rate = (0, 1, -1)  # coefficients in increasing degree
    rate_times_scale = tuple(
        (rate[i] if i < len(rate) else 0) + (rate[i - 1] if i else 0)
        for i in range(len(rate) + 1)
    )
    # Numerator of (t+t^2) * (1-t)/(1+t).
    alternative_numerator = (0, 1, 1 - 1, -1)
    if rate_times_scale != alternative_numerator:
        raise AssertionError("The exact polynomial identity failed")
    t = Fraction(1, 2)
    mobilities = (t, t * (1 + t))
    if mobilities != (Fraction(1, 2), Fraction(3, 4)):
        raise AssertionError("The independent mobility control failed")
    print("The growth curves agree identically for 0 <= t <= 1.")
    print("Independent midpoint mobility distinguishes 1/2 from 3/4.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Run only the exact fixture")
    args = parser.parse_args()
    verify_fixture()
    if not args.offline:
        try:
            with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15) as response:
                work = json.load(response)
            if (work["doi"].casefold() != f"https://doi.org/{DOI}"
                    or work["display_name"].casefold() != TITLE.casefold()):
                raise ValueError("OpenAlex DOI or title mismatch")
            print(f"OpenAlex verified: {work['id']}")
        except (OSError, ValueError, KeyError, AttributeError) as error:
            parser.exit(1, f"Live OpenAlex verification failed: {error}\n")


if __name__ == "__main__":
    main()
