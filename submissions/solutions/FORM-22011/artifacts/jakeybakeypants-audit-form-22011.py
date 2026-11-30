"""Check exact surjection counts for a bounded-moment regression."""

from argparse import ArgumentParser
import json
from math import gcd
from urllib.request import urlopen


def surjections(source_order, target_order):
    return sum(source_order * a % target_order == 0 and gcd(a, target_order) == 1
               for a in range(target_order))


def check():
    targets = (1, 3, 9, 27)
    counts = [[surjections(source, target) for target in targets] for source in (9, 27)]
    assert counts == [[1, 2, 6, 0], [1, 2, 6, 18]]
    print(f"Targets {targets}; C9 and C27 surjection counts {counts}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        doi = "10.4007/annals.2016.183.3.1"
        with urlopen("https://api.openalex.org/works/https://doi.org/" + doi, timeout=15) as response:
            assert json.load(response)["doi"].lower() == "https://doi.org/" + doi
    check()
