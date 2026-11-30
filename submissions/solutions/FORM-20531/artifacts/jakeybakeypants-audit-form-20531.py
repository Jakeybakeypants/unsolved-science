"""Check exact cardinal values for a nearly flat tetrahedron."""

from argparse import ArgumentParser
from fractions import Fraction
import json
from urllib.request import urlopen


def cardinal(point, m):
    x, y, z = point
    return (1 - x - y - m * z, x, y, m * z)


def check():
    for m in (1, 2, 16, 256):
        nodes = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, Fraction(1, m)))
        for i, node in enumerate(nodes):
            assert cardinal(node, m) == tuple(int(i == j) for j in range(4))
        lower_bound = sum(map(abs, cardinal((0, 0, 1), m)))
        assert lower_bound == 2 * m - 1
        print(f"m={m}: exact cardinal basis, Lebesgue lower bound {lower_bound}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        doi = "10.33205/cma.1070020"
        with urlopen("https://api.openalex.org/works/https://doi.org/" + doi, timeout=15) as response:
            assert json.load(response)["doi"].lower() == "https://doi.org/" + doi
    check()
