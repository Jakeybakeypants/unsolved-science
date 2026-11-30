import argparse
from fractions import Fraction
import json
from itertools import product
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W834661076", timeout=20) as response:
            work = json.load(response)
        assert work["id"] == "https://openalex.org/W834661076"
        assert "ANALOGY AND CREATIVITY" in work["display_name"].upper()
        print(work["display_name"])


def moments(rows):
    assert sum(a for a, _ in rows) == sum(c for _, c in rows) == 0
    squares_a = sum(a * a for a, _ in rows)
    squares_c = sum(c * c for _, c in rows)
    products = sum(a * c for a, c in rows)
    return tuple(Fraction(total, len(rows)) for total in (squares_a, squares_c, products))


def marginal(rows, column):
    return {
        score: Fraction(sum(row[column] == score for row in rows), len(rows))
        for score in range(-6, 7, 2)
    }


if __name__ == "__main__":
    check_source()
    reused = [(sum(row[:6]), sum(row[1:])) for row in product((-1, 1), repeat=7)]
    separate = [(sum(row[:6]), sum(row[6:])) for row in product((-1, 1), repeat=12)]
    for column in (0, 1):
        assert marginal(reused, column) == marginal(separate, column)
    assert moments(reused) == (6, 6, 5)
    assert moments(separate) == (6, 6, 0)
    print("Marginals agree; cross-subscale correlation is 5/6 versus 0.")
