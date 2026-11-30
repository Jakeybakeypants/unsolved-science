#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21430."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.4028/www.scientific.net/msf.891.3'
TITLE = 'Open Questions in Nanosegregation'


def verify_fixture():
    def coverage(enthalpy, entropy, inverse_temperature):
        odds = Fraction(2) ** (entropy - enthalpy * inverse_temperature)
        return odds / (1 + odds)

    pairs = ((1, 0), (2, 1))
    first = [coverage(h, s, 1) for h, s in pairs]
    second = [coverage(h, s, 2) for h, s in pairs]
    assert first == [Fraction(1, 3)] * 2
    assert second == [Fraction(1, 5), Fraction(1, 9)]
    print("Equal coverages 1/3 at T=1; 1/5 versus 1/9 at T=1/2.")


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
