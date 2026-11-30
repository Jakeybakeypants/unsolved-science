#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21266."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1021/acs.jpcc.4c07951'
TITLE = 'Open Questions on the Thermal Stability of Primary Electronic Centers in Irradiated MgO Single Crystals'


def verify_fixture():
    reference = (Fraction(3, 4), Fraction(2, 3))
    alternative = (Fraction(5, 6), Fraction(3, 5))
    for cooler, hotter in (reference, alternative):
        if not 0 < hotter < cooler < 1:
            raise AssertionError("Both histories must have greater fractional loss when hotter")
        if cooler * hotter != Fraction(1, 2):
            raise AssertionError("Both histories must match the endpoint")
    difference = alternative[0] - reference[0]
    if difference != Fraction(1, 12):
        raise AssertionError("Unexpected intermediate population discrepancy")
    print("Shared endpoint: 1/2. Intermediate populations: 3/4 and 5/6.")
    print(f"Exact intermediate discrepancy: {difference}.")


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
