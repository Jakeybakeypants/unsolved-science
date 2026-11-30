import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.15708/kscs.40.3.4", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.15708/kscs.40.3.4"
        print(work["display_name"])


def unit_price(item):
    count, total = item
    return Fraction(total, count)


if __name__ == "__main__":
    check_source()
    exposed = ((2, 6), (3, 15))
    held_out = ((4, 28), (5, 45))
    keys = dict(zip(exposed, (3, 5)))
    def lookup(item):
        return keys.get(item, 0)
    def scores(solver):
        return tuple(sum(solver(item) == unit_price(item) for item in test)
                     for test in (exposed, held_out))
    assert scores(lookup) == (2, 0)
    assert scores(unit_price) == (2, 2)
    print("Exposed and held-out correct counts:", scores(lookup), "versus", scores(unit_price))
