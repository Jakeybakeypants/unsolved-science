import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.18500/2304-9790-2025-14-2-127-141", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.18500/2304-9790-2025-14-2-127-141"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    groups = ((4, 2), (7, 4))
    baseline = tuple(Fraction(position, education) for position, education in groups)
    shifted = tuple(Fraction(position + 10, education + 10)
                    for position, education in groups)
    assert baseline == (2, Fraction(7, 4))
    assert shifted == (Fraction(7, 6), Fraction(17, 14))
    assert baseline[0] > baseline[1] and shifted[0] < shifted[1]
    assert baseline[0] > 1 > Fraction(4, 2 + 3)
    print("Group order reverses after shared translation:", baseline, "to", shifted)
    print("Independent education origin moves the first ratio from 2 to 4/5.")
