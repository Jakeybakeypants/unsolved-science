"""Check exact bounds for Maohua Le's divisor-sum inequality."""

import argparse
import json
import urllib.request


def divisor_sum(n):
    return sum(divisor for divisor in range(1, n + 1) if n % divisor == 0)


def exact_check():
    count = 0
    for k in range(1, 11):
        for n in range(4 * k**2, 4 * k**2 + 20, 2):
            half = n // 2
            assert divisor_sum(n) >= n + half
            assert half**2 > (k - 1)**2 * n
            count += 1
    assert count == 100
    assert divisor_sum(36) == 91
    assert 18**2 > (2**2) * 36
    assert divisor_sum(37) == 38
    assert 37 > 1**2
    print(f"{count} even-family controls. sigma(36)=91 and sigma(37)=38.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        try:
            with urllib.request.urlopen(
                "https://api.openalex.org/works/W902086731", timeout=15
            ) as response:
                work = json.load(response)
            assert work["id"] == "https://openalex.org/W902086731"
            abstract_words = work["abstract_inverted_index"]
            assert {"infinitely", "fixed", "divisors"} <= abstract_words.keys()
            print(work["id"], work["display_name"])
        except (OSError, KeyError, TypeError, AssertionError) as error:
            raise SystemExit(f"Live OpenAlex check failed: {error}") from error


if __name__ == "__main__":
    main()
