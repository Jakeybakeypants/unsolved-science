"""Reproduce the annual-minimum versus September target rank reversal."""
import argparse
import json
from fractions import Fraction
from urllib.error import URLError
from urllib.request import urlopen

DOI = "10.1016/j.aosl.2021.100052"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    forecasts = tuple(map(Fraction, ("3.75", "3.91")))
    targets = {"annual daily minimum": Fraction("3.74"),
               "September extent": Fraction("3.92")}
    errors = []
    for name, target in targets.items():
        row = tuple(abs(forecast - target) for forecast in forecasts)
        errors.append(row)
        print(f"{name}: absolute errors {row[0]}, {row[1]} million km²")
    assert errors == [(Fraction(1, 100), Fraction(17, 100)),
                      (Fraction(17, 100), Fraction(1, 100))]
    if not args.offline:
        try:
            with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}",
                         timeout=15) as response:
                work = json.load(response)
        except URLError as error:
            raise SystemExit(f"OpenAlex lookup failed: {error}") from error
        if work["doi"].lower() != f"https://doi.org/{DOI}":
            raise ValueError("OpenAlex DOI mismatch")
        print(f"OpenAlex verified {DOI}")


if __name__ == "__main__":
    main()
