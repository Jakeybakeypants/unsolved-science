import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1016/j.pubrev.2023.102310", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1016/j.pubrev.2023.102310"
        print(work["display_name"])


def reach(successor):
    visited = set()
    node = 0
    while node not in visited:
        visited.add(node)
        node = successor[node]
    return len(visited)


if __name__ == "__main__":
    check_source()
    network = ((1, 2, 3, 4, 5, 0), (1, 2, 0, 4, 5, 3))
    assert all(sorted(edges) == list(range(6)) for edges in network)
    totals = tuple(reach(edges) for edges in network)
    assert totals == (6, 3)
    assert tuple(total >= 5 for total in totals) == (True, False)
    print("Identical in- and out-degrees; final reach:", *totals)
