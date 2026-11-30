import argparse
from fractions import Fraction
import json
from itertools import product
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1080/03069885.2024.2304716", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1080/03069885.2024.2304716"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    observed = (1, 1, 1, 0)
    assert Fraction(sum(observed), len(observed)) == Fraction(3, 4)
    rates = {Fraction(sum(observed + unknown), 8)
             for unknown in product((0, 1), repeat=4)}
    assert rates == {Fraction(count, 8) for count in range(3, 8)}
    assert min(rates) < Fraction(3, 5) <= max(rates)
    print("Respondent rate 3/4; attainable cohort rates from", min(rates), "to", max(rates))
