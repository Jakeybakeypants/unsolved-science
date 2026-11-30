import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1016/j.infoandorg.2023.100454", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1016/j.infoandorg.2023.100454"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    first = frozenset((1, 2, 3))
    second = (frozenset((1, 2, 3)), frozenset((4, 5, 6)))
    assert tuple((len(first), len(group)) for group in second) == ((3, 3), (3, 3))
    reach = tuple(len(first | group) for group in second)
    assert reach == (3, 6)
    assert tuple(count >= 5 for count in reach) == (False, True)
    print("Identical operator counts (3, 3); consortium reach:", *reach)
