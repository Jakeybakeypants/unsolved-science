import argparse
from itertools import permutations
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.54337/ojs.bess.v6i1.8713", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.54337/ojs.bess.v6i1.8713"
        print(work["display_name"])


def assignments(qualified):
    return [order for order in permutations(range(len(qualified)))
            if all(task in choices for task, choices in zip(order, qualified))]


if __name__ == "__main__":
    blocked = ({0, 1}, {0, 1}, {0, 1}, {2, 3})
    feasible = ({0, 1}, {1, 2}, {2, 3}, {3, 0})
    check_source()
    for qualification in (blocked, feasible):
        assert set.union(*qualification) == set(range(4))
        assert all(len(choices) == 2 for choices in qualification)
    assert assignments(blocked) == []
    assert assignments(feasible) == [(0, 1, 2, 3), (1, 2, 3, 0)]
    print("Identical coverage checks; feasible assignment counts: 0, 2.")
