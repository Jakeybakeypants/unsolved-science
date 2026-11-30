"""Exact modular-orientation regression on a loopless multigraph."""
import argparse
from itertools import product
import json
from urllib.request import Request, urlopen

DOI = "10.1016/j.jctb.2011.09.003"
EDGES = [(0, 1)] * 8
K = 3
B = (1, 1)


def check_source():
    req = Request(f"https://api.crossref.org/works/{DOI}",
                  headers={"User-Agent": "UnsolvedScience-FORM-22027/1.0"})
    with urlopen(req, timeout=12) as response:
        item = json.load(response)["message"]
    assert item["DOI"].lower() == DOI
    assert item["title"][0].casefold().startswith("the weak 3-flow conjecture")
    print("Crossref:", item["title"][0])


def outdegree_residues(bits):
    out = [0, 0]
    for edge, direction in zip(EDGES, bits, strict=True):
        out[edge[direction]] += 1
    return tuple(d % K for d in out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        check_source()
    cuts = [{0}, {1}]
    assert min(sum((u in s) != (v in s) for u, v in EDGES) for s in cuts) == 8
    assert (sum(B) - len(EDGES)) % K == 0
    feasible = [b for b in product((0, 1), repeat=8) if outdegree_residues(b) == B]
    assert len(feasible) == 86
    assert outdegree_residues((0, 0, 0, 0, 1, 1, 1, 1)) == B
    assert not any(outdegree_residues((d,) * 8) == B for d in (0, 1))
    print("Independent edge orientations: 86 certificates; tied pair direction: none.")
    print("[PASS] exact modular-orientation regression")


if __name__ == "__main__":
    main()
