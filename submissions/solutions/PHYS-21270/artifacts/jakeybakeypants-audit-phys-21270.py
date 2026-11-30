#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21270."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1002/adem.202402202'
TITLE = 'Supercooled Water Droplets Impacting at High Speed on Superhydrophobic Surfaces: Open Questions Related to Icephobicity'


def verify_fixture():
    pore_depth = Fraction(1)
    configurations = ((Fraction(1, 2), Fraction(1, 2)), (Fraction(1), Fraction(0)))
    volume = [sum(depths) for depths in configurations]
    floor_contacts = [sum(depth == pore_depth for depth in depths) for depths in configurations]
    assert volume == [1, 1]
    assert floor_contacts == [0, 1]
    print("Same intruded volume 1; pore-floor contacts 0 versus 1.")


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
