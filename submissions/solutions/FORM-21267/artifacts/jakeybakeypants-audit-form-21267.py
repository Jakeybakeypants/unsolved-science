"""Exact finite truth-table control for Miller's diagonal at k=1."""

import argparse
import itertools
import json
import urllib.request

WORK = "https://openalex.org/W134133042"


def exact_check():
    for width in (1, 2):
        valuations = set(itertools.product((False, True), repeat=width))
        ordered = sorted(valuations)
        checked = 0
        for selectors in itertools.product((False, True), repeat=len(ordered)):
            models = {value for value, take in zip(ordered, selectors) if take}
            autocomplement_models = valuations - models
            assert not models.intersection(autocomplement_models)
            checked += 1
        assert checked == 2 ** (2 ** width)
        print(f"{width} atoms: {checked} model sets pass the diagonal control")

    valuations = set(itertools.product((False, True), repeat=2))
    assert {value for value in valuations if value[0]} == {
        (True, False), (True, True)
    }
    assert {value for value in valuations if all(value)} == {(True, True)}
    print("p0 leaves p1 undecided; p0 and p1 select one valuation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        try:
            with urllib.request.urlopen(
                "https://api.openalex.org/works/W134133042", timeout=15
            ) as response:
                work = json.load(response)
            assert work["id"] == WORK
            assert "calculus of deductive systems" in work["display_name"].lower()
            print(work["id"], work["display_name"])
        except (OSError, KeyError, AssertionError) as error:
            raise SystemExit(f"Live OpenAlex check failed: {error}") from error


if __name__ == "__main__":
    main()
