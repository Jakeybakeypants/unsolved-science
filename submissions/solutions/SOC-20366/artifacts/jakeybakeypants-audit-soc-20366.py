import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1111/joms.13078", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1111/joms.13078"
        print(work["display_name"])


def dominates(left, right):
    return left != right and all(a >= b for a, b in zip(left, right))


if __name__ == "__main__":
    check_source()
    left, compromise, right = options = ((4, 0), (1, 1), (0, 4))
    assert [option for option in options if min(option) >= 1] == [compromise]
    assert not any(dominates(option, compromise) for option in options)
    midpoint = tuple(Fraction(a + b, 2) for a, b in zip(left, right))
    # The average extreme score exceeds the compromise for each coordinate.
    assert midpoint == (2, 2)
    assert all(a > b for a, b in zip(midpoint, compromise))
    print("Unique floor-feasible option:", compromise, "| Extreme midpoint:", midpoint)
