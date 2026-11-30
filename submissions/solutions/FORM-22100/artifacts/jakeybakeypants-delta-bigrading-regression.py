"""Inspect exact S2 characters of the classical and diagonal coinvariant rings."""
import argparse
import json
from urllib.request import Request, urlopen

DOI = "10.1016/j.aim.2018.01.028"


def source():
    request = Request(f"https://api.crossref.org/works/{DOI}",
                      headers={"User-Agent": "UnsolvedScience-FORM-22100/1.0"})
    with urlopen(request, timeout=12) as response:
        item = json.load(response)["message"]
    assert item["DOI"].lower() == DOI
    assert item["title"][0].casefold().startswith("ordered set partitions")
    print("Crossref:", item["title"][0])


def frobenius(generators):
    # Monomial quotient: divisibility by a generator gives exactly the
    # monomials that die. Each ideal includes both variable squares, or
    # a stronger generator, so all remaining exponents are less than 2.
    assert all(any(i >= a and j >= b for a, b in generators)
               for i, j in [(2, 0), (0, 2)])
    out = {}
    for i in range(2):
        for j in range(2):
            if not any(i >= a and j >= b for a, b in generators):
                # The nontrivial permutation negates both x and y.
                out[i, j] = "sign" if (i + j) % 2 else "trivial"
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source()
    classical = frobenius(((2, 0), (0, 1)))
    diagonal = frobenius(((2, 0), (1, 1), (0, 2)))
    assert classical == {b: s for b, s in diagonal.items() if b[1] == 0}
    assert classical != diagonal and diagonal[0, 1] == "sign"
    print("t=0 proxy accepts; full check rejects (missing sign at bidegree (0,1)).")
    print("[PASS] exact Delta specialization regression")


if __name__ == "__main__":
    main()
