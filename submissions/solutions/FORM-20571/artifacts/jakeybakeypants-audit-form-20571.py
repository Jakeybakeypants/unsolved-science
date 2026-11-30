"""Exact regression for Orihuela, Question 7.

B is the Minkowski sum of the Euclidean unit disk and the segment
from (0,-1) to (0,1). It defines a gauge norm equivalent to Euclidean,
since the disk is contained in B and B is contained in the disk of
radius 2. Its defining function F is C1 and the radial derivative
on F=1 is 2(x*x + max(abs(y)-1,0)*abs(y)) >= 2. The implicit function
theorem applied to F(v/t)=1 gives a Frechet differentiable gauge
away from zero. The constant sequence v_n=q refutes LUR at p.
The Euclidean norm satisfies LUR by the parallelogram identity.
"""
from fractions import Fraction

SOURCE = "https://api.openalex.org/works/W16500134"
EXPECTED = "https://openalex.org/W16500134"


def boundary_function(point):
    x, y = point
    return x*x + max(abs(y)-1, 0)**2


def check():
    p, q = (1, -1), (1, 1)
    midpoint = tuple(Fraction(a+b, 2) for a, b in zip(p, q))
    difference = tuple(a-b for a, b in zip(p, q))
    if p == q or any(boundary_function(v) != 1 for v in (p, q, midpoint, difference)):
        raise ValueError("Invalid flat-segment certificate")
    print("Gauge norms of p, q, midpoint and p-q are all exactly 1.")
    print("The Euclidean gauge on the same vector space is equivalent and LUR.")


import argparse
import json
from urllib.error import URLError
from urllib.request import urlopen


def check_openalex(url, expected):
    with urlopen(url, timeout=12) as response:
        work = json.load(response)
    if expected not in (work.get("id"), work.get("doi")):
        raise ValueError("Unexpected OpenAlex record")
    print("OpenAlex record confirmed", expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    check()
    if not args.offline:
        try:
            check_openalex(SOURCE, EXPECTED)
        except (URLError, TimeoutError, ValueError) as error:
            parser.exit(1, f"Live OpenAlex check failed: {error}\n")


if __name__ == "__main__":
    main()
