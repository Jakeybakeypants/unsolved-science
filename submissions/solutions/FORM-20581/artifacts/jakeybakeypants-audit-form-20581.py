"""Check separating assignments for the three commutation equations."""

from argparse import ArgumentParser
from itertools import combinations, product
import json
from urllib.request import urlopen

PAIRS = tuple(combinations(range(3), 2))


def outcomes(words):
    return tuple(words[i] + words[j] == words[j] + words[i] for i, j in PAIRS)


def check():
    for pair in PAIRS:
        words = ["", "", ""]
        words[pair[0]], words[pair[1]] = "a", "b"
        assert outcomes(words) == tuple(candidate != pair for candidate in PAIRS)
    nonempty = ["".join(word) for size in range(1, 5) for word in product("ab", repeat=size)]
    for words in product(nonempty, repeat=3):
        xy, xz, yz = outcomes(words)
        assert not (xy and xz) or yz
    print(f"3 monoid separating assignments and {len(nonempty)**3} bounded semigroup triples checked")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W1541480695", timeout=15) as response:
            assert json.load(response)["id"] == "https://openalex.org/W1541480695"
    check()
