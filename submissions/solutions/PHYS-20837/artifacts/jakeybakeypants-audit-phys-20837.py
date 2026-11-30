#!/usr/bin/env python3
"""Exact synthetic test of molar-average diffusive flux closure."""

import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = "10.1002/aic.690470508"
TITLE = "An engineering approach to an unsolved problem in multicomponent diffusion"


def absolute_error(prediction, reference):
    return sum(abs(value - target) for value, target in zip(prediction, reference, strict=True))


def verify_fixture():
    reference = (2, -1, -1)
    candidate = (2, -1, 0)
    baseline = (Fraction(9, 4), -1, Fraction(-5, 4))
    truncated = tuple(absolute_error(row[:2], reference[:2]) for row in (candidate, baseline))
    complete = tuple(absolute_error(row, reference) for row in (candidate, baseline))
    totals = tuple(sum(row) for row in (reference, candidate, baseline))
    reconstructed = (*candidate[:2], -sum(candidate[:2]))
    if (truncated, complete, totals, reconstructed) != (
        (0, Fraction(1, 4)), (1, Fraction(1, 2)), (0, 1, 0), reference
    ):
        raise AssertionError("Unexpected flux closure or ranking")
    print("Candidate/baseline error on two species: 0, 1/4")
    print("Candidate/baseline error on all species: 1, 1/2")
    print("Candidate total diffusive flux: 1; required total: 0")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Run the exact check only")
    args = parser.parse_args()
    verify_fixture()
    if not args.offline:
        try:
            with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15) as response:
                work = json.load(response)
            if work["doi"].casefold() != f"https://doi.org/{DOI}" or work["display_name"].casefold() != TITLE.casefold():
                raise ValueError("DOI or title mismatch")
            print(f"OpenAlex verified: {work['id']}")
        except (OSError, ValueError, KeyError, AttributeError) as error:
            parser.exit(1, f"Live OpenAlex verification failed: {error}\n")


if __name__ == "__main__":
    main()
