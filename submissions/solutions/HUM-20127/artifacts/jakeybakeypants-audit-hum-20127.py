#!/usr/bin/env python3
"""Exact witness for HUM-20127."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    # (cohort count, placement in the associated route's professional profile)
    programs = {"balanced": ((10, 8), (10, 8)), "uneven": ((10, 10), (10, 6))}
    route_codes = ("L/19", "SNT/02")
    floor = Fraction(4, 5)
    for name, groups in programs.items():
        pooled = Fraction(sum(y for n, y in groups), sum(n for n, y in groups))
        rates = tuple(Fraction(y, n) for n, y in groups)
        assert pooled == floor
        assert (min(rates) >= floor) == (name == "balanced")
        print(f"{name}: pooled={pooled}, routes={dict(zip(route_codes, map(str, rates), strict=True))}, profile gate={min(rates) >= floor}")


def live_check():
    with urlopen("https://api.openalex.org/works/W2912436519", timeout=12) as response:
        work = json.load(response)
    if work["id"] != "https://openalex.org/W2912436519":
        raise ValueError("Wrong OpenAlex work")
    print(work["display_name"])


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

