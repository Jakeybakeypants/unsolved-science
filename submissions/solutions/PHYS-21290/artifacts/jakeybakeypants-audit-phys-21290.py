#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21290."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.3390/s111110624'
TITLE = 'Surface X-Ray Diffraction Results on the III-V Droplet Heteroepitaxy Growth Process for Quantum Dots: Recent Understanding and Open Questions'


def verify_fixture():
    from collections import Counter

    first = (0, 1, 4, 10, 12, 17)
    second = (0, 1, 8, 11, 13, 17)
    differences = [Counter(a - b for a in support for b in support)
                   for support in (first, second)]
    assert differences[0] == differences[1]
    assert sum(differences[0].values()) == 36
    assert first[0] == second[0] == 0
    assert first[-1] == second[-1] == 17
    assert first != second
    assert tuple(17 - position for position in reversed(first)) != second
    print("All 36 signed-difference multiplicities agree; no translation or reflection matches.")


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
