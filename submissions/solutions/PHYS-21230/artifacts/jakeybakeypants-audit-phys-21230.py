#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21230."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1038/s42004-021-00616-w'
TITLE = 'Open questions on transition metals driving secondary thermal processes in atmospheric aerosols'


def verify_fixture():
    mixtures = ((2, 0, 2), (1, 2, 1))
    response = (1, 2, 3)
    totals = [sum(mixture) for mixture in mixtures]
    absorbances = [
        sum(amount * coefficient for amount, coefficient in zip(mixture, response))
        for mixture in mixtures
    ]
    insoluble_fractions = [
        Fraction(sum(mixture[1:]), total) for mixture, total in zip(mixtures, totals)
    ]
    assert totals == [4, 4]
    assert absorbances == [8, 8]
    assert insoluble_fractions == [Fraction(1, 2), Fraction(3, 4)]
    print("Equal total carbon 4 and absorbance 8; insoluble fractions 1/2 and 3/4.")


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
