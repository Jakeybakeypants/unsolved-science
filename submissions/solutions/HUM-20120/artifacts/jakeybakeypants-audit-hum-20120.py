#!/usr/bin/env python3
"""Exact witness for HUM-20120."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    descriptive_models = [(True, ought) for ought in (False, True)]
    bridged_models = [(good, ought) for good, ought in descriptive_models
                      if (not good) or ought]
    assert descriptive_models == [(True, False), (True, True)]
    assert bridged_models == [(True, True)]
    print("Descriptive premise admits 1 countermodel of 2; explicit bridge admits 0 of 1")


def live_check():
    with urlopen("https://api.crossref.org/works/10.5840/philtheol20201210131", timeout=10) as response:
        record = json.load(response)["message"]
    assert record["DOI"].lower() == "10.5840/philtheol20201210131"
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

