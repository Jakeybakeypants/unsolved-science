#!/usr/bin/env python3
"""Rabung power-residue colourings: rabung.py r k pmax out.json
For primes p = 1 (mod r), colour x in 1..p-1 by the class of x in F_p^* / (r-th powers).
If no k consecutive residues share a class, extend periodically to {0..(k-1)p}, colour the
multiples of p greedily (primes where this fails are skipped), and write the colouring of (k-1)p+1 integers as a certificate
(to be checked with vdw_verify.py).  Reports the largest such prime <= pmax."""
import json, sys
import numpy as np
r, k, pmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
def primes_upto(n):
    s = np.ones(n + 1, dtype=bool); s[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]: s[i * i::i] = False
    return np.nonzero(s)[0]
def classes(p):
    x = np.arange(1, p, dtype=np.int64); e = (p - 1) // r
    res = np.ones(p - 1, dtype=np.int64); b = x.copy()
    while e:
        if e & 1: res = res * b % p
        b = b * b % p; e >>= 1
    vals = {v: i for i, v in enumerate(sorted(set(res.tolist())))}
    return np.array([vals[v] for v in res.tolist()], dtype=np.int8), len(vals)
def bad(col, n, m0, colour):                         # would colouring m0 create a k-AP through m0?
    for d in range(1, (n - 1) // (k - 1) + 1):
        for j in range(k):                            # m0 is the j-th term
            a = m0 - j * d
            if a < 0 or a + (k - 1) * d >= n: continue
            if all((a + i * d == m0) or col[a + i * d] == colour for i in range(k)): return True
    return False
def build(p, c):
    n = (k - 1) * p + 1                               # integers 1..n  <->  m = 0..(k-1)p
    col = [-1] * n
    for m in range(n):
        if m % p: col[m] = int(c[m % p - 1])
    for m0 in range(0, n, p):
        for colour in range(r):
            if not bad(col, n, m0, colour):
                col[m0] = colour; break
        else:
            return None
    return col
col = None
for p in primes_upto(pmax)[::-1]:
    p = int(p)
    if p % r != 1 or p <= k: continue
    c, m = classes(p)
    if m != r: continue
    eq = (c[1:] == c[:-1]).astype(np.int8)          # run of k equal <=> k-1 consecutive eq
    w = np.convolve(eq, np.ones(k - 1, dtype=np.int64), mode="valid")
    if w.size and w.max() == k - 1: continue
    col = build(p, c)
    if col is not None: break
if col is None:
    sys.exit("no prime found")
n = len(col)
alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
json.dump({"r": r, "k": [k] * r, "n": n, "colouring": "".join(alphabet[x] for x in col),
           "construction": "Rabung power-residue colouring, p = %d" % p}, open(sys.argv[4], "w"))
print("r=%d k=%d largest prime <= %d: p=%d, colouring of %d integers written" % (r, k, pmax, p, n))
