"""Check an exact specification witness and verify the source record by default."""

from argparse import ArgumentParser
import json
from urllib.request import urlopen

from fractions import Fraction as Q


def check():
    # The rank-one projector is vv^T/5 with v=(1,2).
    v = (1, 2)
    b = [[2 * (i == j) - Q(3 * v[i] * v[j], 10)
          for j in range(2)] for i in range(2)]
    assert [sum(b[i][j] * v[j] for j in range(2)) for i in range(2)] == [Q(1, 2), 1]
    a_plus_b = [row.copy() for row in b]
    a_plus_b[0][0] -= 1
    diagonal = a_plus_b[0][0]
    determinant = diagonal * a_plus_b[1][1] - a_plus_b[0][1] ** 2
    assert (diagonal, determinant) == (Q(7, 10), Q(1, 5))
    # At s=log(4), the Rayleigh quotient is rational on each block.
    m = 10
    rayleigh = (Q(2**m) + Q(4, 2**m)) / 5
    assert rayleigh == Q(52429, 256) and rayleigh > 200
    print(f"Positive leading minor {diagonal}, determinant {determinant}; block 10 Rayleigh quotient {rayleigh}")

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen('https://api.openalex.org/works/W107779635', timeout=15) as response:
            record = json.load(response)
        assert record["id"] == 'https://openalex.org/W107779635'
    check()
