import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1007/s10649-012-9430-x", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1007/s10649-012-9430-x"
        print(work["display_name"])


def cells(triple):
    return {
        1: 25 - triple,
        2: 23 + triple,
        3: 0,
        4: 4 + triple,
        5: 0,
        6: 61 - 2 * triple,
        7: triple,
    }


if __name__ == "__main__":
    check_source()
    margins = (25, 84, 65)
    for triple in range(min(margins) + 1):
        counts = cells(triple)
        assert min(counts.values()) >= 0
        assert counts[7] == triple
        assert sum(counts.values()) == 113
        assert tuple(sum(n for mask, n in counts.items() if mask & bit)
                     for bit in (1, 2, 4)) == margins
    print("All 26 triple-overlap counts from 0 through 25 are attainable.")
