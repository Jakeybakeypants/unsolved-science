#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21180."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1021/acs.langmuir.6b04558'
TITLE = 'Facet-Specific Adsorption of Tripeptides at Aqueous Au Interfaces: Open Questions in Reconciling Experiment and Simulation'


def verify_fixture():
    fractions = (Fraction(1, 4), Fraction(3, 4))
    candidates = ((7, 3), (1, 5))
    readings = [
        tuple(fraction * au111 + (1 - fraction) * au100 for fraction in fractions)
        for au111, au100 in candidates
    ]
    assert (candidates[0][0] - candidates[0][1]) * (candidates[1][0] - candidates[1][1]) < 0
    assert readings == [(4, 6), (4, 2)]
    assert fractions[0] - fractions[1] == Fraction(-1, 2)
    print("Same first mixed slope 4 with opposite facet preferences; second slopes 6 and 2.")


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
