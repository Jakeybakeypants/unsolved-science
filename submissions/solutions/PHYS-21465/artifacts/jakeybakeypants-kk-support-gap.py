"""Exact regression for the circle compactification criterion of arXiv:1509.06374 §3.3."""
import argparse
from fractions import Fraction as Q
import json
from urllib.request import Request, urlopen

DOI = "10.1007/JHEP02(2016)140"


def check_source():
    req = Request("https://api.crossref.org/works/" + DOI,
                  headers={"User-Agent": "Unsolved Science PHYS-21465 reproducibility"})
    with urlopen(req, timeout=12) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI.casefold()
    assert record["title"][0].casefold() == (
        "sharpening the weak gravity conjecture with dimensional reduction")
    print("Crossref verified", record["title"][0])


def exact_check():
    # Eq. (81) with mu=1, zero Wilson line, and Z0=21/20 gives
    # Z(n)=(Z0,n)/sqrt(1+n^2); include negatives and pure KK poles.
    z = Q(21, 20)
    p = 2*z  # projection numerator onto the rational normal (2,1)
    # ||Z(n)||^2-1=(z^2-1)/(1+n^2)>0 for every n.
    assert z*z > 1
    # For every integer n, (p+1)^2(1+n^2)-2(p+n)^2
    # = (n-1)*(a*n+b). The latter is nonnegative: for n<=0 both
    # factors are negative; n=1 vanishes; for n>=2 both are positive.
    a, b = p*p + 2*p - 1, p*p - 2*p - 1
    assert (a, b-a, -b) == ((p+1)**2-2, -4*p, (p+1)**2-2*p*p)
    assert a > 0 and b < 0 and 2*a+b > 0
    h2 = (p+1)**2/2  # exact squared maximum attained at n=1
    assert h2 == Q(961, 200) and h2 > 1  # pure KK poles project onto +/-1
    x, y = Q(19, 20), Q(3, 10)
    t = 2*x+y
    assert x*x+y*y == Q(397, 400) < 1
    assert t == Q(11, 5) and t*t > h2 and t > 0
    print("[PASS] Strictly interior rational point outside the entire tower's closed hull.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        check_source()
    exact_check()


if __name__ == "__main__":
    main()
