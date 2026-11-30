import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W7236528061", timeout=20) as response:
            work = json.load(response)
        assert work["id"] == "https://openalex.org/W7236528061"
        assert "UNIVERSITIES OF TURIN" in work["display_name"].upper()
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    entrants = 81
    withdrawals = 34
    crude = Fraction(withdrawals, entrants)
    assert crude - Fraction(1, 3) == Fraction(7, 81)
    histories = ((10, 24), (16, 18))
    assert all(early + late == withdrawals and late > early for early, late in histories)
    risks = tuple(Fraction(early, entrants) for early, _ in histories)
    assert risks[1] - risks[0] == Fraction(2, 27)
    print("Reported crude fraction:", crude, "| Compatible example two-year risks:", *risks)
