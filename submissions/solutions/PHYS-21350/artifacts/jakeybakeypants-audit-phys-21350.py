#!/usr/bin/env python3
"""Exact synthetic verification fixture for PHYS-21350."""
import argparse
import json
from fractions import Fraction
from urllib.request import urlopen

DOI = '10.48550/arxiv.1102.2432'
TITLE = 'Observations and Open Questions in Beam-Beam Interaction'


def verify_fixture():
    def multiply(left, right):
        return tuple(tuple(sum(a * b for a, b in zip(row, column))
                           for column in zip(*right)) for row in left)

    def drift(length):
        return ((1, length), (0, 1))

    kick = ((1, 0), (-1, 1))
    arrangements = ((Fraction(3, 2), Fraction(3, 2)),
                    (Fraction(1, 2), Fraction(5, 2)))
    traces = []
    for a, b in arrangements:
        assert a + b == 3
        (m00, m01), (m10, m11) = multiply(multiply(drift(a), kick),
                                         multiply(drift(b), kick))
        assert m00 * m11 - m01 * m10 == 1
        traces.append(m00 + m11)
    assert traces == [Fraction(-7, 4), Fraction(-11, 4)]
    assert abs(traces[0]) < 2 < abs(traces[1])
    print("Equal aggregate drift and kicks; traces -7/4 and -11/4 straddle stability.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Run only the exact fixture")
    args = parser.parse_args()
    verify_fixture()
    if not args.offline:
        try:
            with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15) as response:
                work = json.load(response)
            if (work["doi"].casefold() != f"https://doi.org/{DOI}"
                    or work["display_name"].casefold() != TITLE.casefold()):
                raise ValueError("OpenAlex DOI or title mismatch")
            print(f"OpenAlex verified: {work['id']}")
        except (OSError, ValueError, KeyError, AttributeError) as error:
            parser.exit(1, f"Live OpenAlex verification failed: {error}\n")


if __name__ == "__main__":
    main()
