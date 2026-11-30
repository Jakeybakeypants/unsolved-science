"""Exact check of the required palette for Cereceda's conjecture."""
from collections import deque
from itertools import product

DOI = "10.1016/j.jctb.2022.01.006"
EXPECTED = "https://doi.org/" + DOI
SOURCE = "https://api.openalex.org/works/" + EXPECTED
CYCLE = range(6)
START = (0, 1, 2, 0, 1, 2)
TARGET = (0, 1, 0, 1, 0, 1)


def proper(coloring):
    return all(coloring[i] != coloring[(i+1)%6] for i in CYCLE)


def distances(k):
    queue = deque([START])
    distance = {START: 0}
    while queue:
        coloring = queue.popleft()
        for i in CYCLE:
            forbidden = {coloring[i-1], coloring[i], coloring[(i+1)%6]}
            for color in range(k):
                if color in forbidden:
                    continue
                next_coloring = coloring[:i] + (color,) + coloring[i+1:]
                if next_coloring not in distance:
                    distance[next_coloring] = distance[coloring] + 1
                    queue.append(next_coloring)
    return distance


def check():
    # C6 has minimum and maximum degree two, hence degeneracy two.
    below = distances(3)
    allowed = distances(4)
    all_allowed = sum(proper(colors) for colors in product(range(4), repeat=6))
    if not all(map(proper, (START, TARGET))) or len(below) != 1 or TARGET in below:
        raise ValueError("Expected a frozen coloring with three colors")
    if len(allowed) != all_allowed or TARGET not in allowed:
        raise ValueError("Four-color BFS should reach all proper colorings")
    print(f"k=3: start component {len(below)}. k=4: start component {len(allowed)}.")
    print(f"At k=4, exact distance between the two endpoints: {allowed[TARGET]}.")


import argparse
import json
from urllib.error import URLError
from urllib.request import urlopen


def check_openalex(url, expected):
    with urlopen(url, timeout=12) as response:
        work = json.load(response)
    if expected not in (work.get("id"), work.get("doi")):
        raise ValueError("Unexpected OpenAlex record")
    print("OpenAlex record confirmed", expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    check()
    if not args.offline:
        try:
            check_openalex(SOURCE, EXPECTED)
        except (URLError, TimeoutError, ValueError) as error:
            parser.exit(1, f"Live OpenAlex check failed: {error}\n")


if __name__ == "__main__":
    main()
