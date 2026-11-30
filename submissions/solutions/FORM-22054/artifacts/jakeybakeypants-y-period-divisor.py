"""An exact A1 x A1 regression for a shift bound versus minimal period."""
import argparse
from fractions import Fraction
import json
from urllib.request import Request, urlopen

DOI = "10.4007/annals.2013.177.1.3"


def check_source():
    req = Request(f"https://api.crossref.org/works/{DOI}",
                  headers={"User-Agent": "UnsolvedScience-FORM-22054/1.0"})
    with urlopen(req, timeout=12) as response:
        msg = json.load(response)["message"]
    assert msg["DOI"].lower() == DOI
    assert msg["title"][0].casefold().startswith("the periodicity conjecture")
    print("Crossref:", msg["title"][0])


def orbit(state, reciprocal):
    yield state
    for _ in range(8):
        a, b = state
        state = (b, reciprocal(a))
        yield state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        check_source()
    bound = 2 * (2 + 2)
    # Each symbolic value is a Laurent monomial x^a y^b. With no diagram
    # edges, y_(t+2) = 1/y_t, which negates both exponents.
    symbolic = list(orbit(((1, 0), (0, 1)), lambda z: (-z[0], -z[1])))
    minimal = next(i for i in range(1, bound + 1) if symbolic[i] == symbolic[0])
    assert minimal == 4 and symbolic[bound] == symbolic[0]
    assert minimal != bound and bound % minimal == 0
    exact = list(orbit((Fraction(2), Fraction(3)), lambda z: 1 / z))
    assert exact[4] == exact[8] == exact[0] != exact[2]
    print("A1 x A1: identity at shift 8, generic least period 4.")
    print("[PASS] exact period-divisibility regression")


if __name__ == "__main__":
    main()
