import argparse
from itertools import combinations
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W3191483761", timeout=20) as response:
            work = json.load(response)
        assert work["id"] == "https://openalex.org/W3191483761"
        assert work["display_name"].startswith("New Approaches to Islamic Law and the Documentary Record before 1500")
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    edges = (("A", "X"), ("A", "Y"), ("B", "X"))
    valid = [pairs for size in range(len(edges) + 1)
             for pairs in combinations(edges, size)
             if all(len(set(side)) == size for side in zip(*pairs))]
    count = lambda pairs: 4 - len(pairs)
    assert {count(pairs) for pairs in valid} == {2, 3, 4}
    assert count((edges[0],)) == 3
    assert count((edges[1], edges[2])) == 2
    print("Admissible document counts: 2, 3, 4. First-edge greedy count: 3.")
