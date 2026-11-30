#!/usr/bin/env python3
"""Exact witness for HUM-20081."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    from itertools import product

    # A unary operation denotes one application of “desire to desire”.
    functions = list(product(range(2), repeat=2))
    disagreements = [(operation, a) for operation in functions for a in range(2)
                     if operation[operation[a]] != operation[a]]
    assert disagreements == [((1, 0), 0), ((1, 0), 1)]
    print("Scope mismatch in 2 of 8 operation/input pairs")


def live_check():
    with urlopen("https://api.crossref.org/works/10.1007/s10892-019-09311-4", timeout=10) as response:
        record = json.load(response)["message"]
    assert record["DOI"].lower() == "10.1007/s10892-019-09311-4"
    print(record["title"][0])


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

