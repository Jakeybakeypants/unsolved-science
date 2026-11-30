import argparse
import json
from urllib.request import urlopen

from itertools import combinations


def check_source():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen('https://api.openalex.org/works/https://doi.org/10.1080/03080188.2022.2148889', timeout=20) as response:
            work = json.load(response)
        assert 'https://doi.org/10.1080/03080188.2022.2148889'.lower() == work['doi'].lower()
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    cells = range(4)
    hazardous = {0, 1}
    overlaps = {len(hazardous.intersection(occupied)) for occupied in combinations(cells, 2)}
    lower = max(0, len(hazardous) + 2 - len(cells))
    upper = min(len(hazardous), 2)
    assert overlaps == set(range(lower, upper + 1)) == {0, 1, 2}
    print("Same hazard and occupancy totals; attainable exposures:", sorted(overlaps))
