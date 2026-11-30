import argparse
from itertools import product
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1177/26317877211005780", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1177/26317877211005780"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    slots = range(2)
    assignments = list(product(slots, repeat=2))
    hard_feasible = [pair for pair in assignments if len(set(pair)) == 2]
    conventional = [pair for pair in hard_feasible if pair[0] == pair[1]]
    assert hard_feasible == [(0, 1), (1, 0)]
    assert conventional == []
    print("Conventional assignments:", len(conventional), "| Hard-feasible assignments:", hard_feasible)
