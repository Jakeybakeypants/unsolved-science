"""PHYS-20837: exact synthetic ternary flux benchmark; no material data."""
import argparse
import json
from fractions import Fraction as Q
from urllib.request import Request, urlopen

DOI = "10.1002/aic.690470508"


def source_check():
    request = Request(f"https://api.crossref.org/works/{DOI}",
                      headers={"User-Agent": "UnsolvedScience-PHYS-20837-spec-audit"})
    with urlopen(request, timeout=20) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI
    assert record["title"][0].casefold() == (
        "an engineering approach to an unsolved problem in multicomponent diffusion"
    )
    assert "cross" in record["abstract"].casefold()
    assert "material" in record["abstract"].casefold()
    print(f"Crossref publisher deposit verified: {DOI}")


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def apply(matrix, vector):
    return tuple(dot(row, vector) for row in matrix)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source_check()

    # Equal-molar-volume, zero-total-flux synthetic frame: sum(g) = 0.
    # P is the orthogonal projection onto the sum-zero plane.
    P = tuple(tuple(Q(int(i == j)) - Q(1, 3) for j in range(3)) for i in range(3))
    h = (1, 1, -2)
    D = tuple(tuple(P[i][j] + Q(h[i] * h[j], 6) for j in range(3)) for i in range(3))
    u, v = (1, -1, 0), (0, 1, -1)
    ones = (1, 1, 1)
    assert apply(P, ones) == apply(D, ones) == (0, 0, 0)
    assert all(a[i][j] == a[j][i] for a in (P, D) for i in range(3) for j in range(3))
    # u and h span the tangent plane and are orthogonal eigenvectors.
    assert dot(u, h) == 0
    assert apply(P, u) == apply(D, u) == u
    assert apply(P, h) == h and apply(D, h) == tuple(2 * x for x in h)
    # All multiples of u, including train/test split by magnitude, are blind by linearity.
    for scale in (-3, -1, Q(1, 7), 1, 4):
        g = tuple(scale * x for x in u)
        assert apply(P, g) == apply(D, g)
    # Species 1 has zero own gradient, yet only D predicts its nonzero flux.
    flux = lambda matrix: tuple(-y for y in apply(matrix, v))
    assert flux(P) == (0, -1, 1)
    assert flux(D) == (Q(-1, 2), Q(-3, 2), 2)
    assert sum(flux(P)) == sum(flux(D)) == 0
    print("[PASS] Rank-one fixtures alias two positive tangent-space operators; "
          "second independent gradient reveals species-1 cross flux -1/2 vs 0.")


if __name__ == "__main__":
    main()
