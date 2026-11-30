import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def concentration(amounts):
    total = sum(amounts)
    return sum(Fraction(amount, total) ** 2 for amount in amounts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        doi = "10.3280/scre2014-001006"
        with urlopen(f"https://api.openalex.org/works/https://doi.org/{doi}", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == f"https://doi.org/{doi}"
        print(work["display_name"])
    profiles = ((40, 40, 10, 10), (55, 5, 20, 20))
    detailed = tuple(concentration(profile) for profile in profiles)
    grouped = tuple(concentration((sum(profile[:2]), sum(profile[2:]))) for profile in profiles)
    assert detailed == (Fraction(17, 50), Fraction(77, 200))
    assert grouped == (Fraction(17, 25), Fraction(13, 25))
    assert detailed[0] < detailed[1] and grouped[0] > grouped[1]
    print("Detailed:", *detailed, "| Grouped:", *grouped)


if __name__ == "__main__":
    main()
