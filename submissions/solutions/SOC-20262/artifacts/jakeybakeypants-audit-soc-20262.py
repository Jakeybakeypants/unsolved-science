#!/usr/bin/env python3
"""Exact witness for SOC-20262."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    # Two hypothetical matched service cohorts, each with 100 eligible cases.
    pilot_before, pilot_after = Fraction(40, 100), Fraction(60, 100)
    pilot_change = pilot_after - pilot_before
    comparison_before = Fraction(40, 100)
    for name, comparison_successes, expected in (
        ("stationary comparison", 40, Fraction(1, 5)),
        ("faster-improving comparison", 70, Fraction(-1, 10)),
    ):
        comparison_change = Fraction(comparison_successes, 100) - comparison_before
        adjusted_change = pilot_change - comparison_change
        assert pilot_change == Fraction(1, 5)
        assert adjusted_change == expected
        print(f"{name}: pilot change={pilot_change}, adjusted change={adjusted_change}")


def live_check():
    doi = "10.1080/23299460.2022.2040870"
    with urlopen(f"https://api.crossref.org/works/{doi}", timeout=12) as response:
        record = json.load(response)["message"]
    if record["DOI"].casefold() != doi:
        raise ValueError("Unexpected Crossref DOI")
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

