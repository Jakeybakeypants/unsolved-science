"""Exact synthetic fixture for a joint-stratum reporting rule."""
import argparse
from fractions import Fraction
import json
from urllib.request import urlopen

DOI = "10.1177/26317877211020323"


def rates(table):
    return tuple(Fraction(sum(line), 8) for line in (*table, *zip(*table)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == f"https://doi.org/{DOI}"
        assert work["display_name"].casefold() == "grand challenges, feminist answers"
        print(work["display_name"])
    before = ((2, 2), (2, 2))
    after = ((1, 3), (3, 1))
    assert rates(before) == rates(after) == (Fraction(1, 2),) * 4
    changes = tuple(Fraction(y-x, 4) for row, new in zip(before, after) for x, y in zip(row, new))
    assert changes == (Fraction(-1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(-1, 4))
    print("All four marginal rates stay at 1/2. Joint-cell changes:", ", ".join(map(str, changes)))


if __name__ == "__main__":
    main()
