#!/usr/bin/env python3
"""Product (Xu-type) colouring certifying W(4,6) > 139 * 1131 = 157,209.

chi1: 2-colouring of Z_139 with no 6-term AP modulo 139 (difference != 0 mod 139);
chi2: 2-colouring of {1..1131} with no 6-term AP (W(2,6) = 1132).
colour(m) = 2*chi1(m mod 139) + chi2(m // 139 + 1)  for m = 0..157208 (integer i = m+1).
A 6-term AP with difference d: if 139 does not divide d its residues form a 6-term AP in
Z_139 (chi1 not constant); otherwise the quotients form a 6-term AP in {1..1131}
(chi2 not constant).  The script does not rely on this argument: the resulting colouring
is written as a certificate and must be checked with vdw_verify.py.

Usage: product_w4_6.py chi2_file out.json
  chi2_file: a good 2-colouring of {1..1131} as a string of 1131 characters over {a,b}
  or {0,1} (e.g. certificates/W_2_6_226.cert of github.com/marijnheule/vdWaerden with one
  integer added in front; the script tries both colours for the added integer).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vdw_verify
p, k = 139, 6
def cyclic_ok(chi):
    for a in range(p):
        for d in range(1, p):
            c = chi[a]
            if all(chi[(a + j * d) % p] == c for j in range(1, k)):
                return False
    return True
qr = {x * x % p for x in range(1, p)}
chi1 = None
for zero in (0, 1):
    cand = [zero] + [1 if x in qr else 0 for x in range(1, p)]
    if cyclic_ok(cand):
        chi1 = cand
        break
assert chi1 is not None, "quadratic-residue colouring of Z_139 has a cyclic 6-term AP"
raw = [ch for ch in open(sys.argv[1]).read() if ch in "ab01"]
base = [0 if ch in "a0" else 1 for ch in raw]
chi2 = None
if len(base) == 1131 and vdw_verify.verify(2, [6, 6], 1131, base)[0]:
    chi2 = base
else:
    for c in (0, 1):
        for cand in ([c] + base, base + [c]):
            if len(cand) == 1131 and vdw_verify.verify(2, [6, 6], 1131, cand)[0]:
                chi2 = cand
assert chi2 is not None, "no good 2-colouring of {1..1131} obtained"
n = p * 1131
col = "".join(str(2 * chi1[m % p] + chi2[m // p]) for m in range(n))
json.dump({"r": 4, "k": [6, 6, 6, 6], "n": n, "colouring": col,
           "construction": "product of the quadratic-residue colouring of Z_139 and a good 2-colouring of {1..1131}"},
          open(sys.argv[2], "w"))
print("wrote", sys.argv[2], "n =", n)
