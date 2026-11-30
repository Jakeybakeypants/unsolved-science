"""Exact threshold-comparison regression for arXiv:1606.08438 Eq. (4.12)."""
import argparse
from fractions import Fraction as F
import json
from urllib.request import Request, urlopen

DOI = "10.1007/JHEP10(2016)159"


def check_source():
    req = Request("https://api.crossref.org/works/" + DOI,
                  headers={"User-Agent": "Unsolved Science PHYS-21477 reproducibility"})
    with urlopen(req, timeout=12) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI.casefold()
    assert record["title"][0].casefold() == (
        "the weak gravity conjecture in three dimensions")
    print("Crossref verified", record["title"][0])


def threshold(q, level=4, central_charge=24):
    # Parity-symmetric, spinless zero-mass threshold, unshifted weights.
    return F(central_charge, 12) + F(q*q, level)


def exact_check():
    # These records are synthetic input to the threshold comparator,
    # not states claimed to exist in a consistent AdS3/CFT2 spectrum.
    n = 4
    q, h = -1, F(3, 2)
    assert h >= F(q*q, 2*n)  # check current-algebra lower bound per side
    assert q % n == 3 and threshold(q) == F(9, 4)
    assert threshold(q % n) == F(17, 4)
    assert threshold(q) < 2*h < threshold(q % n)  # false accept
    q, h = 5, F(4)
    assert h >= F(q*q, 2*n)
    assert q % n == 1 and threshold(q) == F(33, 4)
    assert threshold(q % n) == F(9, 4)
    assert threshold(q % n) < 2*h < threshold(q)  # false reject
    print("[PASS] Residue substitution flips both threshold decisions.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        check_source()
    exact_check()


if __name__ == "__main__":
    main()
