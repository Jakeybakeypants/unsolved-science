"""Check the power-growth hypotheses exactly at p=9/2."""
import argparse
from fractions import Fraction
import json
import urllib.request

DOI = "10.22541/au.170665677.73627206/v1"


def exact_check():
    exponent = Fraction(9, 2)
    assert 4 < exponent < 5
    for j in range(1, 33):
        large = j**2
        f_large = j**7
        primitive = Fraction(2 * j**9, 9)
        assert exponent * primitive == large * f_large
        assert Fraction(f_large, large**4) == Fraction(1, j)
        small = Fraction(1, j**2)
        f_small = Fraction(1, j**7)
        assert f_small / small == Fraction(1, j**5)
    print("p=9/2: exact growth controls passed for all 32 positive squares and reciprocals.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        with urllib.request.urlopen(
            f"https://api.crossref.org/works/{DOI}", timeout=15
        ) as response:
            work = json.load(response)["message"]
        assert work["DOI"].lower() == DOI
        assert "ouyang and zhang" in work["title"][0].lower()
        print(work["DOI"], work["title"][0])


if __name__ == "__main__":
    main()
