import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1111/ijmr.12324", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1111/ijmr.12324"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    after = ((6, 12), (6, 16))
    local = tuple(Fraction(own - 10, 10) for own, _ in after)
    system = tuple(Fraction(sum(sites) - 20, 20) for sites in after)
    assert local == (Fraction(-2, 5),) * 2
    assert system == (Fraction(-1, 10), Fraction(1, 10))
    print("Local changes:", *local, "| System changes:", *system)
