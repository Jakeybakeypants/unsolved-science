#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21250."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.3390/su142316186'
TITLE = 'Side Effects of Wind Energy: Review of Three Topics—Status and Open Questions'


def verify_fixture():
    # Columns are daytime and nighttime. Values are normalized anomalies.
    off = (Fraction(2), Fraction(0))
    on = (Fraction(9, 4), Fraction(1, 4))
    off_counts, on_counts = (3, 1), (1, 3)

    def mean(values, counts):
        return sum(value * count for value, count in zip(values, counts)) / sum(counts)

    assert tuple(a - b for a, b in zip(on, off)) == (Fraction(1, 4),) * 2
    pooled = mean(on, on_counts) - mean(off, off_counts)
    standardized = mean(on, (1, 1)) - mean(off, (1, 1))
    assert (pooled, standardized) == (Fraction(-3, 4), Fraction(1, 4))
    print("Pooled contrast -3/4; day/night standardized contrast +1/4.")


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
