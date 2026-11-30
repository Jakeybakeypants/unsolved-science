import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.3389/fpsyg.2022.833057", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.3389/fpsyg.2022.833057"
        print(work["display_name"])


def responses(levels, threshold):
    return tuple(level >= threshold for level in levels)


if __name__ == "__main__":
    check_source()
    initial = (0, 1, 2, 3)
    shifted = tuple(level + 1 for level in initial)
    reference = responses(initial, 2)
    changed_construct = responses(shifted, 2)
    changed_threshold = responses(initial, 1)
    assert Fraction(sum(reference), 4) == Fraction(1, 2)
    assert changed_construct == changed_threshold
    assert Fraction(sum(changed_construct), 4) == Fraction(3, 4)
    print("Reference positive rate: 1/2. Both alternatives: 3/4 with identical responses.")
