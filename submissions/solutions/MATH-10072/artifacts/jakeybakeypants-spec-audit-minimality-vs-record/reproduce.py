#!/usr/bin/env python3
"""Reproducer for the MATH-10072 spec audit. Standard library only.

  python3 reproduce.py            # offline: uses the bundled n=6 file
  python3 reproduce.py --fetch    # also re-downloads the n=6 file from arXiv

1. Builds the classic recursive superpermutation (length sum_{k=1..n} k!) for
   n = 1..7 and checks each with verify_superperm.verify().
2. Proves the minimum length for n = 1..4 by exhaustive branch-and-bound over
   the overlap graph: order the permutations by first occurrence; consecutive
   ones a, b start at least d(a, b) = n - (longest suffix of a that is a prefix
   of b) apart, so length >= n + (weight of a Hamiltonian path), and every path
   gives a string of exactly that length. The search returns the minimum path.
3. Verifies Houston's 872-symbol n = 6 superpermutation (arXiv:1408.5108,
   ancillary file superperm-6-866.txt) after checking its SHA-256.
4. Writes results.json next to this script.
Exit 0 iff every check matches the expected value.
"""
import hashlib
import itertools
import json
import math
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_superperm import KNOWN_MINIMUM, lower_bound, verify  # noqa: E402

N6_URL = "https://arxiv.org/src/1408.5108v1/anc/superperm-6-866.txt"
N6_FILE = os.path.join(HERE, "superperm-6-866.txt")
N6_SHA256 = "875b33ad5b2f68e451acbcf7b5e697a784ec8fd2cd39954cd64d1d6bdd6665f0"  # file bytes, incl. trailing newline


def recursive_superperm(n):
    """S(1) = '1'; S(n): for each permutation p of 1..n-1 in order of first
    occurrence in S(n-1), form p + n + p, and join the blocks with maximal overlap."""
    s = "1"
    for m in range(2, n + 1):
        perms, seen = [], set()
        for i in range(len(s) - (m - 1) + 1):
            w = s[i:i + m - 1]
            if len(set(w)) == m - 1 and w not in seen:
                seen.add(w)
                perms.append(w)
        out = ""
        for p in perms:
            block = p + str(m) + p
            k = min(len(out), len(block))
            while k and not out.endswith(block[:k]):
                k -= 1
            out += block[k:]
        s = out
    return s


def overlap_weight(a, b):
    n = len(a)
    for k in range(n - 1, 0, -1):
        if a[n - k:] == b[:k]:
            return n - k
    return n


def min_superperm_length(n):
    """Exact minimum by depth-first branch-and-bound over the overlap graph."""
    if n == 1:
        return 1, 0
    perms = ["".join(p) for p in itertools.permutations("123456789"[:n])]
    idx = {p: i for i, p in enumerate(perms)}
    N = len(perms)
    w = [[overlap_weight(a, b) for b in perms] for a in perms]
    order = [sorted((j for j in range(N) if j != i), key=lambda j: w[i][j]) for i in range(N)]
    full = (1 << N) - 1
    best = [sum(math.factorial(k) for k in range(1, n + 1)) - n + 1]  # one above the construction
    seen = {}
    nodes = [0]

    def dfs(cur, mask, cost, left):
        nodes[0] += 1
        if mask == full:
            if cost < best[0]:
                best[0] = cost
            return
        if cost + left >= best[0]:  # each unvisited permutation costs >= 1
            return
        key = (cur, mask)
        if seen.get(key, 1 << 30) <= cost:
            return
        seen[key] = cost
        for j in order[cur]:
            if not mask >> j & 1:
                dfs(j, mask | 1 << j, cost + w[cur][j], left - 1)

    start = idx["123456789"[:n]]  # by symmetry (relabelling) any start works
    sys.setrecursionlimit(10000)
    dfs(start, 1 << start, 0, N - 1)
    return n + best[0], nodes[0]


def main():
    fetch = "--fetch" in sys.argv[1:]
    ok = True
    results = {"problem_id": "MATH-10072", "construction": [], "exhaustive_minimum": [], "n6_record": None}

    for n in range(1, 8):
        s = recursive_superperm(n)
        r = verify({"n": n, "string": s})
        expected = sum(math.factorial(k) for k in range(1, n + 1))
        good = r["valid"] and len(s) == expected
        ok &= good
        results["construction"].append({
            "n": n, "length": len(s), "expected_sum_k_factorial": expected,
            "valid": r["valid"], "classification": r.get("classification"),
            "proven_lower_bound": r["proven_lower_bound"],
            "sha256": hashlib.sha256(s.encode()).hexdigest(), "pass": good})
        print(f"construction n={n}: length {len(s)} valid={r['valid']} {r.get('classification')}")

    for n in range(1, 5):
        m, nodes = min_superperm_length(n)
        good = m == KNOWN_MINIMUM[n] and m >= lower_bound(n)
        ok &= good
        results["exhaustive_minimum"].append({
            "n": n, "minimum_length": m, "oeis_A180632": KNOWN_MINIMUM[n],
            "proven_lower_bound": lower_bound(n), "search_nodes": nodes, "pass": good})
        print(f"exhaustive n={n}: minimum {m} (OEIS {KNOWN_MINIMUM[n]}), {nodes} nodes")
    results["exhaustive_minimum_note"] = ("n = 5 (minimum 153) is not searched here; it was settled by "
                                          "computer search and confirmed with Concorde in arXiv:1408.5108.")

    if fetch:
        with urllib.request.urlopen(N6_URL, timeout=60) as resp:
            data = resp.read()
    else:
        with open(N6_FILE, "rb") as fh:
            data = fh.read()
    digest = hashlib.sha256(data).hexdigest()
    s6 = data.decode("ascii").strip()
    r6 = verify({"n": 6, "string": s6})
    good = digest == N6_SHA256 and r6["valid"] and len(s6) == 872
    ok &= good
    results["n6_record"] = {
        "source_url": N6_URL, "fetched_live": fetch, "file_sha256": digest,
        "expected_sha256": N6_SHA256, "length": len(s6), "valid": r6["valid"],
        "classification": r6.get("classification"),
        "proven_lower_bound": r6["proven_lower_bound"], "record_length": r6["record_length"],
        "open_gap": [r6["proven_lower_bound"], r6["record_length"]], "pass": good}
    print(f"n=6 Houston string: length {len(s6)} valid={r6['valid']} sha256 ok={digest == N6_SHA256}"
          f"; open gap {r6['proven_lower_bound']}..{r6['record_length']}")

    results["all_pass"] = bool(ok)
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")
    print("ALL PASS" if ok else "FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
