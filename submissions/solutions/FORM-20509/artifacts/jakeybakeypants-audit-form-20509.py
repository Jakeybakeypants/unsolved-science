"""Exact commutator fixture for the affine and constant densities."""
from argparse import ArgumentParser
from fractions import Fraction
from json import load
from urllib.error import URLError
from urllib.request import urlopen

DOI = "10.1155/s1026022604401022"


def apply_collision(u, phi):
    u0, u1 = u
    p0, p1 = phi
    # u(x)phi(s)-u(s)phi(x) = c(x-s).
    # Its quotient by |x-s| integrates to c[(x+1)-(1-x)].
    return 0, 2 * (u1 * p0 - u0 * p1)


def legendre(u):
    return 0, 2 * u[1]


def exact():
    for slope, expected in [(0, 0), (Fraction(1, 4), -1)]:
        phi = Fraction(1, 2), slope
        assert 2 * phi[0] == 1 and phi[0] - abs(phi[1]) > 0
        test = (1, 0)
        lk = legendre(apply_collision(test, phi))
        kl = apply_collision(legendre(test), phi)
        result = tuple(a - b for a, b in zip(lk, kl))
        assert result == (0, expected)
        print(f"slope={slope}, [L,K_phi]1={result[0]} + ({result[1]})x")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact()
    if not args.offline:
        try:
            with urlopen("https://api.crossref.org/works/" + DOI, timeout=10) as response:
                work = load(response)["message"]
        except URLError as error:
            parser.exit(1, f"Crossref lookup failed: {error}\n")
        assert work["DOI"].lower() == DOI
        print("Crossref verified:", work["title"][0])


if __name__ == "__main__":
    main()
