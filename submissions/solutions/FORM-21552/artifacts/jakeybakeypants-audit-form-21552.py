"""Check odd writhe under a crossing switch of one flat shadow."""
import argparse
import json
import urllib.request

DOI = "10.4064/bc103-0-1"


def odd_writhe(word, signs):
    total = 0
    for label, sign in signs.items():
        first, second = (i for i, value in enumerate(word) if value == label)
        if (second - first - 1) % 2:
            total += sign
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    # Each signed arrow is (over-position, under-position, crossing sign).
    original = {"A": (0, 2, 1), "B": (1, 3, 1)}
    switched = {**original, "A": (2, 0, -1)}
    values = []
    for diagram in (original, switched):
        word = [None] * 4
        for label, (over, under, sign) in diagram.items():
            word[over] = word[under] = label
        assert word == list("ABAB")
        values.append(odd_writhe(word, {a: v[2] for a, v in diagram.items()}))
    assert values == [2, 0]
    print("Both lifts have flat word ABAB. Odd writhes: 2 and 0.")
    if not args.offline:
        with urllib.request.urlopen(
            f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15
        ) as response:
            work = json.load(response)
        assert work["doi"].lower() == f"https://doi.org/{DOI}"
        assert "virtual knot theory" in work["display_name"].lower()
        print(work["id"], work["display_name"])


if __name__ == "__main__":
    main()
