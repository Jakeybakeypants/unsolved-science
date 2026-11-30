import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1007/s11577-023-00896-1", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1007/s11577-023-00896-1"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    options = (Fraction(1, 4), Fraction(3, 4))
    targets = (Fraction(3, 8), sum(options) / 2, Fraction(5, 8))
    losses = tuple(tuple(abs(value - target) for value in options) for target in targets)
    assert losses == ((Fraction(1, 8), Fraction(3, 8)),
                      (Fraction(1, 4), Fraction(1, 4)),
                      (Fraction(3, 8), Fraction(1, 8)))
    print("Exact absolute-deviation ties occur at", targets[1], "and ranking reverses across it.")
