#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21160."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1002/cphc.202100659'
TITLE = 'Ultrafast Spectroscopy of Fe(II) Complexes Designed for Solar‐Energy Conversion: Current Status and Open Questions'


def observe(response, populations):
    return sum(weight * population for weight, population in zip(response, populations))


def verify_fixture():
    unresolved, resolving = (1, 1), (1, 2)
    # The two columns are the coefficients of t and t^2 in the
    # difference between histories. The constant coefficient is zero.
    difference_columns = ((-1, 1), (1, -1))
    assert tuple(observe(unresolved, column) for column in difference_columns) == (0, 0)
    assert unresolved[0] * resolving[1] - unresolved[1] * resolving[0] == 1
    t = Fraction(1, 2)
    probe = tuple(observe(resolving, (1 - q, q)) for q in (t, t**2))
    assert probe == (Fraction(3, 2), Fraction(5, 4))
    print("First trace identical; the calibrated second probe gives 3/2 versus 5/4.")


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
