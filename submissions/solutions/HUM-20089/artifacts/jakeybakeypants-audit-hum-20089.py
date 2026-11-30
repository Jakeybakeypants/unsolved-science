#!/usr/bin/env python3
"""Exact witness for HUM-20089."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    # Each row is the intension over two worlds at the indicated context.
    target = {"c0": (True, False), "c1": (False, True)}
    constant_character = {"c0": (True, False), "c1": (True, False)}
    matching_character = target.copy()
    for name, candidate in (("constant", constant_character),
                            ("matching", matching_character)):
        counts = tuple(sum(a == b for a, b in zip(row, candidate[context], strict=True))
                       for context, row in target.items())
        fixed = Fraction(counts[0], 2)
        all_contexts = Fraction(sum(counts), 4)
        assert fixed == 1
        assert all_contexts == (Fraction(1, 2) if name == "constant" else 1)
        print(f"{name}: fixed-context={fixed}, all-context={all_contexts}")


def live_check():
    doi = "10.1080/00048402.2020.1774627"
    with urlopen(f"https://api.crossref.org/works/{doi}", timeout=12) as response:
        work = json.load(response)["message"]
    if work["DOI"].casefold() != doi:
        raise ValueError("Wrong Crossref work")
    print(work["title"][0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        try:
            live_check()
        except (OSError, ValueError, KeyError) as error:
            parser.exit(1, f"Live lookup failed: {error}\n")

