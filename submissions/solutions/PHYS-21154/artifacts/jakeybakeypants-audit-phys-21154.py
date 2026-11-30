#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21154."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1016/j.triboint.2025.111326'
TITLE = 'Modeling in tribology: Recent advances, applications, and open questions'


def verify_fixture():
    heights = (3, -1, -1, -1)
    surfaces = (heights, tuple(-height for height in heights))
    autocorrelations = [
        tuple(sum(surface[i] * surface[(i + lag) % 4] for i in range(4))
              for lag in range(4))
        for surface in surfaces
    ]
    assert autocorrelations == [(12, -4, -4, -4)] * 2
    loads = []
    areas = []
    for surface, plane in zip(surfaces, (Fraction(1), Fraction(1, 3))):
        forces = tuple(max(0, height - plane) for height in surface)
        loads.append(sum(forces))
        areas.append(Fraction(sum(force > 0 for force in forces), len(forces)))
    assert loads == [2, 2]
    assert areas == [Fraction(1, 4), Fraction(3, 4)]
    print("Equal power spectra and total normal load 2; contact fractions 1/4 and 3/4.")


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
