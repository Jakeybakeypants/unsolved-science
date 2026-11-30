"""Exact synthetic SOC-20507 benchmark: identical tape, different quote midpoints."""
import argparse
import json
import urllib.request
from fractions import Fraction

DOI = "10.3905/jpm.2022.1.384"


def crossref():
    req = urllib.request.Request(
        f"https://api.crossref.org/works/{DOI}",
        headers={"User-Agent": "UnsolvedScience-SOC-20507-source-check/1.0"},
    )
    with urllib.request.urlopen(req, timeout=25) as response:
        work = json.load(response)["message"]
    if work["DOI"].casefold() != DOI or "equity market structure" not in work["title"][0].casefold():
        raise ValueError("Unexpected primary-paper identity")
    print("Crossref verified:", work["title"][0])


def history(tape, half_spread):
    """All prices are in half-dollar ticks; side -1 trades bid, +1 ask."""
    rows = []
    for price, side in tape:
        mid = price - side * half_spread
        bid, ask = mid - half_spread, mid + half_spread
        assert price == (bid if side < 0 else ask)
        rows.append((price, side, bid, ask))
    return rows


def returns(prices):
    return tuple(Fraction(new - old, old) for old, new in zip(prices, prices[1:]))


def sum_squares(values):
    return sum(x * x for x in values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if not args.offline:
        crossref()
    tape = [(198, -1), (202, 1)] * 2
    wide, narrow = history(tape, 2), history(tape, 1)
    assert [x[:2] for x in wide] == [x[:2] for x in narrow] == tape
    trade_r = [returns([x[0] for x in rows]) for rows in (wide, narrow)]
    mids = [[Fraction(x[2] + x[3], 2) for x in rows] for rows in (wide, narrow)]
    assert trade_r[0] == trade_r[1]
    assert mids == [[200, 200, 200, 200], [199, 201, 199, 201]]
    mid_rv = [sum_squares(returns(x)) for x in mids]
    assert mid_rv[0] == 0 < mid_rv[1]
    print("Identical transaction realised variation:", sum_squares(trade_r[0]))
    print("Different midpoint realised variation:", *mid_rv)
    print("[PASS] exact quote-observability counterexample")


if __name__ == "__main__":
    main()
