#!/usr/bin/env python3
"""Exact witness for SOC-20591."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def exact_check():
    # Synthetic cell means in order (neither, A only, B only, both).
    for name, cells, expected in (("complementary", (0, 0, 0, 2), 2),
                                  ("substitutes", (0, 2, 2, 2), -2)):
        neither, a_only, b_only, both = map(Fraction, cells)
        bundle_gain = both - neither
        interaction = bundle_gain - (a_only - neither) - (b_only - neither)
        assert (bundle_gain, interaction) == (2, expected)
        print(f"{name}: bundle gain={bundle_gain}, interaction={interaction}")


def live_check():
    work_id = "https://openalex.org/W1545270846"
    with urlopen("https://api.openalex.org/works/W1545270846", timeout=12) as response:
        record = json.load(response)
    if record["id"] != work_id:
        raise ValueError("Unexpected OpenAlex work")
    print(record["display_name"])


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

