"""PHYS-21172: exact flux-averaging identifiability fixture; no event data."""
import argparse
from fractions import Fraction as Q
import json
from urllib.request import Request, urlopen

DOI = "10.1016/j.physrep.2015.04.001"


def source_check():
    request = Request(f"https://api.crossref.org/works/{DOI}",
                      headers={"User-Agent": "UnsolvedScience-PHYS-21172"})
    with urlopen(request, timeout=20) as response:
        article = json.load(response)["message"]
    assert article["DOI"].casefold() == DOI
    assert article["title"][0].casefold().startswith(
        "recent advances and open questions in neutrino-induced"
    )
    print(f"Crossref source verified: {DOI}")


def fold(matrix, flux):
    return tuple(sum(x * w for x, w in zip(row, flux, strict=True))
                 for row in matrix)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source_check()
    # Rows are observed kinematic bins; columns are incident-energy bins.
    a = ((4, 2), (1, 5))
    b = ((2, 4), (3, 3))
    # Even matching the inclusive response at each energy doesn't fix bin shapes.
    assert tuple(map(sum, zip(*a))) == tuple(map(sum, zip(*b))) == (5, 7)
    phi = (Q(1, 2), Q(1, 2))
    psi = (Q(3, 4), Q(1, 4))
    assert fold(a, phi) == fold(b, phi) == (3, 3)
    assert fold(a, psi) == (Q(7, 2), 2)
    assert fold(b, psi) == (Q(5, 2), 3)
    assert sum(fold(a, psi)) == sum(fold(b, psi)) == Q(11, 2)
    assert phi[0] * psi[1] - phi[1] * psi[0] == Q(-1, 4)
    print("[PASS] Exact calibration-bin and inclusive-energy matches do not "
          "fix held-out flux-folded kinematic shapes.")


if __name__ == "__main__":
    main()
