"""Check an exact specification witness and verify the source record by default."""

from argparse import ArgumentParser
import json
from urllib.request import urlopen

def product(x, y, modulus):
    result = 0
    degree = modulus.bit_length() - 1
    while y:
        if y & 1:
            result ^= x
        y >>= 1
        x <<= 1
        if x >> degree:
            x ^= modulus
    return result


def fibers(modulus):
    order = 1 << (modulus.bit_length() - 1)
    counts = [0] * order
    for x in range(order):
        cube = product(product(x, x, modulus), x, modulus)
        for y in range(order):
            counts[cube ^ product(y, y, modulus) ^ y] += 1
    return counts


def check():
    # F2 and F2[z]/(z^2+z+1), whose quadratic has no F2 roots.
    assert fibers(0b10) == [2, 2]
    assert fibers(0b111) == [8, 8, 0, 0]
    print("F2 fibers [2, 2]; F4 fibers [8, 8, 0, 0]")

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen('https://api.openalex.org/works/W2048858936', timeout=15) as response:
            record = json.load(response)
        assert record["id"] == "https://openalex.org/W2048858936"
        assert record["doi"].lower() == "https://doi.org/10.1016/s1071-5797(02)00008-4"
    check()
