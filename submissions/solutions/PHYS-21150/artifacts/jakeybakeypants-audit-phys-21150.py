#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21150."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.3389/fspas.2019.00064'
TITLE = 'Kinetic Plasma Turbulence: Recent Insights and Open Questions From 3D3V Simulations'


def verify_fixture():
    compact = ((-1, Fraction(1, 2)), (1, Fraction(1, 2)))
    dilute = ((-2, Fraction(1, 8)), (0, Fraction(3, 4)), (2, Fraction(1, 8)))
    moments = [
        tuple(sum(weight * velocity**power for velocity, weight in measure)
              for power in range(5))
        for measure in (compact, dilute)
    ]
    assert moments == [(1, 0, 1, 0, 1), (1, 0, 1, 0, 4)]
    print("Matching moments through order three: (1, 0, 1, 0); fourth moments 1 and 4.")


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
