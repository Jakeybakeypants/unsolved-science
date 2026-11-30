"""Exact saturation-length identifiability fixture."""
import argparse
import json
from fractions import Fraction as F
from urllib.request import urlopen

DOI = "10.1039/d4sm01289e"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    pairs = ((F(1, 2), F(1, 2)), (F(1), F(3, 4)))
    observed = []
    for alpha, r in pairs:
        first, second = (alpha * (1 - r**n) for n in (1, 2))
        recovered = second / first - 1
        assert (first / (1 - recovered), recovered) == (alpha, r)
        observed.append((first, second))
        print(f"alpha={alpha}, retention={r}: K(t)={first}, K(2t)={second}")
    assert observed == [(F(1, 4), F(3, 8)), (F(1, 4), F(7, 16))]
    if not args.offline:
        with urlopen("https://api.openalex.org/works/W4406986948", timeout=15) as response:
            work = json.load(response)
        if work["doi"].lower() != f"https://doi.org/{DOI}":
            raise ValueError("OpenAlex DOI mismatch")
        print(f"OpenAlex verified {DOI}")


if __name__ == "__main__":
    main()
