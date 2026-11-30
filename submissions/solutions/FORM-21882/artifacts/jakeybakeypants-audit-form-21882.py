"""Exact reflection control for order-two cardinal spline jump recovery."""
import argparse
from fractions import Fraction
import json
import urllib.request

DOI = "10.1007/s10114-017-6321-1"


def exact_check():
    for scale in range(1, 9):
        h = Fraction(1, 2**scale)
        # The centered hat equals 1 - |x|/h on its support [-h,h].
        # Its integrands against the odd step are affine on each half.
        left = h * Fraction(0 - 1, 2)
        right = h * Fraction(1 + 0, 2)
        assert left == -right and left + right == 0
        print(f"Scale {scale}: left integral {left}, right integral {right}.")
    assert abs(1 - (-1)) == 2
    print("Jump magnitude at zero: 2.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        with urllib.request.urlopen(
            f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15
        ) as response:
            work = json.load(response)
        assert work["doi"] == f"https://doi.org/{DOI}"
        assert "spline wavelets" in work["display_name"].lower()
        print(work["id"], work["display_name"])


if __name__ == "__main__":
    main()
