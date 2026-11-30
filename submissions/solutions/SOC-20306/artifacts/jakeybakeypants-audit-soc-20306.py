import argparse
from itertools import product
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1177/00218863221113316", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1177/00218863221113316"
        print(work["display_name"])


def swings(weights, quota, partner):
    others = [weight for index, weight in enumerate(weights) if index != partner]
    totals = (sum(weight * vote for weight, vote in zip(others, votes))
              for votes in product((0, 1), repeat=len(others)))
    return sum(total < quota <= total + weights[partner] for total in totals)


if __name__ == "__main__":
    check_source()
    equal = tuple(swings((1, 1, 1), 2, partner) for partner in range(3))
    unilateral = tuple(swings((3, 1, 1), 3, partner) for partner in range(3))
    assert equal == (2, 2, 2)
    assert unilateral == (4, 0, 0)
    print("Pivotal coalition counts:", equal, "versus", unilateral)
