"""Check the exact common depth-N cover and distinct refinement."""

from argparse import ArgumentParser
from fractions import Fraction as Q
import json
from urllib.request import urlopen


def check():
    for n in (1, 2, 5, 8):
        prefix = [Q(1, 2**i) for i in range(1, n + 1)]
        width = Q(1, 2**n)
        ternary_first = 2 * width / 3
        assert ternary_first / (1 - Q(1, 3)) == width
        starts = {Q(0)}
        for term in prefix:
            starts |= {x + term for x in starts}
        assert sorted(starts) == [j * width for j in range(2**n)]
        assert sum(prefix) + width == 1
        assert width - 2 * (width / 2) == 0
        assert width - 2 * (width - ternary_first) == width / 3
        print(f"N={n}, common cover [0,1], ternary first gap width {width / 3}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W3109971232", timeout=15) as response:
            assert json.load(response)["id"] == "https://openalex.org/W3109971232"
    check()
