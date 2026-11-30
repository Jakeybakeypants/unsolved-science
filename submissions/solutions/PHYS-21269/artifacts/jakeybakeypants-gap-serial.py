"""Exact synthetic particle-spacing test. No flow simulation or material data."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from urllib.request import Request, urlopen

DOI = "10.1088/2515-7639/ad9634"


def check_source():
    url = f"https://api.crossref.org/works/{DOI}"
    req = Request(url, headers={"User-Agent": "UnsolvedScience-PHYS-21269"})
    with urlopen(req, timeout=20) as reply:
        record = json.load(reply)["message"]
    assert record["DOI"].casefold() == DOI
    assert record["title"][0].lower().startswith(
        "viscoelastic ordering in microfluidic devices"
    )
    print(f"Crossref source verified: {DOI}")


def histogram_distance(left, right, lag):
    def counts(gaps):
        return Counter(sum(gaps[i:i + lag]) for i in range(len(gaps) - lag + 1))
    a, b = counts(left), counts(right)
    return Fraction(sum(abs(a[x] - b[x]) for x in a.keys() | b.keys()), 2 * sum(a.values()))


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--offline", action="store_true")
    if not options.parse_args().offline:
        check_source()
    # Synthetic dimensionless center-to-center gaps; radius/contact not modeled.
    reference = (1, 3) * 4
    baseline = (1, 3) * 3 + (1, 2)
    clustered = (1,) * 4 + (3,) * 4
    marginal = tuple(histogram_distance(reference, g, 1) for g in (baseline, clustered))
    two_gap = tuple(histogram_distance(reference, g, 2) for g in (baseline, clustered))
    assert marginal == (Fraction(1, 8), Fraction(0))
    assert two_gap == (Fraction(1, 7), Fraction(6, 7))
    assert marginal[1] < marginal[0] and two_gap[1] > two_gap[0]
    print("[PASS] Marginal spacing ranks clustered candidate higher (0 vs 1/8); "
          "two-gap distributions rank it lower (6/7 vs 1/7).")


if __name__ == "__main__":
    main()
