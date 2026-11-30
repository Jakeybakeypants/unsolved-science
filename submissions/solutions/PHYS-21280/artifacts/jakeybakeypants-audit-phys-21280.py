#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21280."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.1109/access.2023.3255404'
TITLE = 'Neural Networks for Aircraft Trajectory Prediction: Answering Open Questions About Their Performance'


def verify_fixture():
    from itertools import combinations

    starts = set(range(4))
    targets = {start: set(range(start + 5, start + 10)) for start in starts}
    minimum_overlaps = []
    for training_split in combinations(sorted(starts), 2):
        testing_split = starts.difference(training_split)
        minimum_overlaps.append(min(
            len(targets[train] & targets[test])
            for train in training_split for test in testing_split
        ))
    assert len(minimum_overlaps) == 6 and min(minimum_overlaps) == 2
    print("All six balanced splits share at least two raw targets per cross-split window pair.")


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
