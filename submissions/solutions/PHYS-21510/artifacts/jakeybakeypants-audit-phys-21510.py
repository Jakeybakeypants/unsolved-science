#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21510."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1007/jhep04(2016)157'
TITLE = 'Axion monodromy and the weak gravity conjecture'


def verify_fixture():
    def inradius_squared(lengths):
        return 1 / sum(1 / length**2 for length in lengths)

    radius_squared = Fraction(4 - 3, 4 - 2)
    short = (Fraction(3, 4),) * 2
    control = (Fraction(1),) * 2
    assert all(length**2 > radius_squared for length in short)
    assert inradius_squared(short) == Fraction(9, 32) < radius_squared
    assert inradius_squared(control) == radius_squared
    print("Both coordinate tests pass at 9/16; hull squared inradius 9/32 fails the 1/2 target.")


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
