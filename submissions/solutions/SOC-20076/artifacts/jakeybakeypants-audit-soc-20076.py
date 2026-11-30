import argparse
from itertools import product
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W2769957722", timeout=20) as response:
            work = json.load(response)
        assert work["id"] == "https://openalex.org/W2769957722"
        assert "Applications of Cooperative Games" in work["display_name"]
        print(work["display_name"])


def fixed_points(x, y):
    return tuple((a, b) for a, b in product((0, 1), repeat=2)
                 if (a, b) == (x & b, y | a))


def swings(game, voter):
    return sum(game[case[:voter] + (1,) + case[voter + 1:]] - value
               for case, value in game.items() if case[voter] == 0)


if __name__ == "__main__":
    check_source()
    coalitions = tuple(product((0, 1), repeat=2))
    assert fixed_points(1, 0) == ((0, 0), (1, 1))
    least = {case: min(fixed_points(*case))[0] for case in coalitions}
    greatest = {case: max(fixed_points(*case))[0] for case in coalitions}
    assert tuple(least.values()) == (0, 0, 0, 1)
    assert tuple(greatest.values()) == (0, 0, 1, 1)
    counts = tuple(tuple(swings(game, voter) for voter in range(2))
                   for game in (least, greatest))
    assert counts == ((1, 1), (2, 0))
    print("Banzhaf swings under least and greatest resolutions:", *counts)
