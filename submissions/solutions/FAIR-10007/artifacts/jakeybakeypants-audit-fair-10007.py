#!/usr/bin/env python3
"""Check the whole-cake denominator for the FAIR-10007 value floor."""

import argparse
from fractions import Fraction
import json
from urllib.error import URLError
from urllib.request import Request, urlopen


DOI = "10.1109/focs.2016.52"


def verify_source():
    request = Request(
        f"https://api.openalex.org/works/https://doi.org/{DOI}",
        headers={"User-Agent": "UnsolvedScience-FAIR-10007-spec-audit/1.0"},
    )
    with urlopen(request, timeout=15) as response:
        work = json.load(response)
    if work["doi"].casefold() != f"https://doi.org/{DOI}":
        raise ValueError("OpenAlex DOI mismatch")
    print(f"OpenAlex source verified: {work['id']}")


def check_witness():
    # Identical uniform valuations give each interval its exact length.
    pieces = tuple((Fraction(i, 12), Fraction(i + 1, 12)) for i in range(3))
    lengths = tuple(right - left for left, right in pieces)
    if not all(0 <= left < right <= 1 for left, right in pieces):
        raise SystemExit("Invalid interval")
    if any(right > next_left for (_, right), (next_left, _) in zip(pieces, pieces[1:])):
        raise SystemExit("Overlapping intervals")
    envy_free = all(own >= other for own in lengths for other in lengths)
    assigned = sum(lengths)
    floor = Fraction(1, 3 * len(pieces))
    whole_share = min(lengths)
    assigned_share = whole_share / assigned
    if not envy_free or not whole_share < floor <= assigned_share:
        raise SystemExit("Denominator witness failed")
    print(f"Envy-free: {envy_free}. Residue: {1 - assigned}.")
    print(f"Minimum share of assigned value: {assigned_share} (PASS at {floor}).")
    print(f"Minimum share of whole cake: {whole_share} (FAIL at {floor}).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="skip live OpenAlex lookup")
    if not parser.parse_args().offline:
        try:
            verify_source()
        except (URLError, TimeoutError, KeyError, ValueError) as exc:
            parser.exit(1, f"OpenAlex lookup failed: {exc}\n")
    check_witness()


if __name__ == "__main__":
    main()
