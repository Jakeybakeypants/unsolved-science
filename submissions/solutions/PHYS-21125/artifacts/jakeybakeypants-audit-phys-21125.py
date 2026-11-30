#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21125."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1039/d3sm01740k'
TITLE = 'Ductile-to-brittle transition and yielding in soft amorphous materials: perspectives and open questions'


def verify_fixture():
    # Piecewise-constant gradients on two equal half-gap intervals.
    localized = ((2, 0), (0, 2))
    uniform = ((1, 1), (1, 1))
    for history in (localized, uniform):
        assert all(Fraction(sum(window), 2) == 1 for window in history)
        assert tuple(Fraction(sum(half_gap), 2) for half_gap in zip(*history)) == (1, 1)
    contrasts = [tuple(abs(left - right) for left, right in history)
                 for history in (localized, uniform)]
    assert contrasts == [(2, 2), (0, 0)]
    print("Matching plate speeds and time-averaged profiles; contrasts (2, 2) and (0, 0).")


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
